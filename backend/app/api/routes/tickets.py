from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.comment import Comment
from app.models.enums import DepartmentEnum, RoleEnum, TicketPriorityEnum, TicketStatusEnum
from app.models.ticket import Ticket
from app.models.user import User
from app.models.worklog import WorkLog
from app.schemas.ticket import (
    CommentCreate,
    CommentRead,
    TicketAssign,
    TicketCreate,
    TicketDetail,
    TicketListItem,
    TicketPriorityUpdate,
    TicketStatusUpdate,
    TicketUpdate,
    WorkLogCreate,
    WorkLogRead,
)
from app.services.events import publish_event
from app.services.ticket_service import (
    add_history,
    apply_closed_at,
    enforce_status_transition,
    publish_ticket_event,
    ticket_select_with_relations,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


def apply_visibility(query, current_user: User):
    if current_user.role == RoleEnum.MEISTER:
        return query.filter(Ticket.created_by_id == current_user.id)
    if current_user.role == RoleEnum.WERKSTATTLEITER:
        return query.filter(Ticket.department == current_user.department)
    if current_user.role == RoleEnum.MITARBEITENDE:
        return query.filter(Ticket.assigned_to_id == current_user.id)
    if current_user.role == RoleEnum.BEREICHSLEITER:
        return query.filter(Ticket.department == current_user.department, Ticket.status != TicketStatusEnum.ERLEDIGT)
    raise HTTPException(status_code=403, detail="Unbekannte Rolle.")


def get_ticket_or_404(db: Session, ticket_id: int, current_user: User) -> Ticket:
    query = apply_visibility(ticket_select_with_relations(), current_user).filter(Ticket.id == ticket_id)
    ticket = db.execute(query).unique().scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket nicht gefunden.")
    return ticket


@router.get("", response_model=list[TicketListItem])
def list_tickets(
    search: str | None = Query(default=None),
    status_filter: TicketStatusEnum | None = Query(default=None, alias="status"),
    priority: TicketPriorityEnum | None = None,
    assignee_id: int | None = None,
    department: DepartmentEnum | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[TicketListItem]:
    id_query = apply_visibility(db.query(Ticket.id), current_user)

    if search:
        pattern = f"%{search}%"
        id_query = id_query.filter(or_(Ticket.title.ilike(pattern), Ticket.description.ilike(pattern)))
    if status_filter:
        id_query = id_query.filter(Ticket.status == status_filter)
    if priority:
        id_query = id_query.filter(Ticket.priority == priority)
    if assignee_id:
        id_query = id_query.filter(Ticket.assigned_to_id == assignee_id)
    if department:
        id_query = id_query.filter(Ticket.department == department)

    ticket_ids = [ticket_id for (ticket_id,) in id_query.order_by(Ticket.updated_at.desc()).all()]
    if not ticket_ids:
        return []

    tickets = (
        db.execute(apply_visibility(ticket_select_with_relations(), current_user).filter(Ticket.id.in_(ticket_ids)))
        .unique()
        .scalars()
        .all()
    )
    tickets.sort(key=lambda item: item.updated_at, reverse=True)
    return [TicketListItem.model_validate(ticket) for ticket in tickets]


@router.post("", response_model=TicketDetail, status_code=status.HTTP_201_CREATED)
def create_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TicketDetail:
    if current_user.role != RoleEnum.MEISTER:
        raise HTTPException(status_code=403, detail="Nur Meister duerfen Tickets erstellen.")
    if payload.department != current_user.department:
        raise HTTPException(status_code=403, detail="Tickets duerfen nur im eigenen Bereich erstellt werden.")

    ticket = Ticket(
        title=payload.title,
        description=payload.description,
        department=payload.department,
        status=TicketStatusEnum.NEU,
        priority=TicketPriorityEnum.MITTEL,
        created_by_id=current_user.id,
    )
    db.add(ticket)
    db.flush()
    add_history(db, ticket, "ticket_erstellt", current_user, new_value=TicketStatusEnum.NEU.value)
    db.commit()
    publish_ticket_event("ticket.created", ticket, current_user)
    return TicketDetail.model_validate(get_ticket_or_404(db, ticket.id, current_user))


@router.get("/{ticket_id}", response_model=TicketDetail)
def get_ticket(ticket_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> TicketDetail:
    return TicketDetail.model_validate(get_ticket_or_404(db, ticket_id, current_user))


@router.patch("/{ticket_id}", response_model=TicketDetail)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TicketDetail:
    ticket = get_ticket_or_404(db, ticket_id, current_user)

    if current_user.role == RoleEnum.MEISTER and ticket.created_by_id != current_user.id:
        raise HTTPException(status_code=403, detail="Nur eigene Tickets duerfen bearbeitet werden.")
    if current_user.role not in {RoleEnum.MEISTER, RoleEnum.WERKSTATTLEITER}:
        raise HTTPException(status_code=403, detail="Ticketbearbeitung ist fuer diese Rolle nicht erlaubt.")

    old_value = f"{ticket.title} | {ticket.description}"
    ticket.title = payload.title
    ticket.description = payload.description
    ticket.updated_at = datetime.utcnow()
    add_history(db, ticket, "ticket_bearbeitet", current_user, old_value=old_value, new_value=f"{ticket.title} | {ticket.description}")
    db.commit()
    return TicketDetail.model_validate(get_ticket_or_404(db, ticket_id, current_user))


@router.patch("/{ticket_id}/priority", response_model=TicketDetail)
def update_priority(
    ticket_id: int,
    payload: TicketPriorityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TicketDetail:
    ticket = get_ticket_or_404(db, ticket_id, current_user)
    if current_user.role != RoleEnum.WERKSTATTLEITER:
        raise HTTPException(status_code=403, detail="Nur Werkstattleiter duerfen priorisieren.")

    old_priority = ticket.priority
    ticket.priority = payload.priority
    add_history(db, ticket, "prioritaet_geaendert", current_user, old_value=old_priority.value, new_value=payload.priority.value)
    db.commit()
    return TicketDetail.model_validate(get_ticket_or_404(db, ticket_id, current_user))


@router.patch("/{ticket_id}/assign", response_model=TicketDetail)
def assign_ticket(
    ticket_id: int,
    payload: TicketAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TicketDetail:
    ticket = get_ticket_or_404(db, ticket_id, current_user)
    if current_user.role != RoleEnum.WERKSTATTLEITER:
        raise HTTPException(status_code=403, detail="Nur Werkstattleiter duerfen Tickets zuweisen.")
    if ticket.status == TicketStatusEnum.ERLEDIGT:
        raise HTTPException(status_code=400, detail="Erledigte Tickets duerfen nicht erneut zugewiesen werden.")

    assignee = db.query(User).filter(User.id == payload.assigned_to_id, User.is_active.is_(True)).first()
    if not assignee:
        raise HTTPException(status_code=404, detail="Mitarbeitender nicht gefunden.")
    if assignee.department != ticket.department or assignee.role != RoleEnum.MITARBEITENDE:
        raise HTTPException(status_code=400, detail="Zuweisung nur an aktive Mitarbeitende desselben Bereichs moeglich.")

    old_assignee = ticket.assigned_to.username if ticket.assigned_to else None
    old_status = ticket.status
    ticket.assigned_to_id = assignee.id
    ticket.status = TicketStatusEnum.ZUGEWIESEN
    ticket.updated_at = datetime.utcnow()
    add_history(db, ticket, "ticket_zugewiesen", current_user, old_value=old_assignee, new_value=assignee.username)
    add_history(db, ticket, "status_geaendert", current_user, old_value=old_status.value, new_value=ticket.status.value)
    db.commit()
    refreshed = get_ticket_or_404(db, ticket_id, current_user)
    publish_ticket_event("ticket.assigned", refreshed, current_user)
    return TicketDetail.model_validate(refreshed)


@router.patch("/{ticket_id}/status", response_model=TicketDetail)
def update_status(
    ticket_id: int,
    payload: TicketStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TicketDetail:
    ticket = get_ticket_or_404(db, ticket_id, current_user)
    old_status = ticket.status
    enforce_status_transition(ticket, payload.status, current_user)
    ticket.status = payload.status
    ticket.updated_at = datetime.utcnow()
    apply_closed_at(ticket)
    add_history(db, ticket, "status_geaendert", current_user, old_value=old_status.value, new_value=payload.status.value)
    db.commit()
    return TicketDetail.model_validate(get_ticket_or_404(db, ticket_id, current_user))


@router.post("/{ticket_id}/comments", response_model=CommentRead, status_code=status.HTTP_201_CREATED)
def add_comment(
    ticket_id: int,
    payload: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CommentRead:
    ticket = get_ticket_or_404(db, ticket_id, current_user)

    comment = Comment(ticket_id=ticket.id, author_id=current_user.id, text=payload.text, is_question=payload.is_question)
    db.add(comment)
    add_history(db, ticket, "kommentar_hinzugefuegt", current_user, new_value="rueckfrage" if payload.is_question else "kommentar")
    db.commit()
    comment = db.query(Comment).options(joinedload(Comment.author)).filter(Comment.id == comment.id).first()
    publish_event(
        "ticket.comment_added",
        {"ticket_id": ticket.id, "ticket_title": ticket.title, "author": current_user.username, "is_question": payload.is_question},
    )
    return CommentRead.model_validate(comment)


@router.post("/{ticket_id}/worklogs", response_model=WorkLogRead, status_code=status.HTTP_201_CREATED)
def add_worklog(
    ticket_id: int,
    payload: WorkLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WorkLogRead:
    ticket = get_ticket_or_404(db, ticket_id, current_user)
    if current_user.role != RoleEnum.MITARBEITENDE or ticket.assigned_to_id != current_user.id:
        raise HTTPException(status_code=403, detail="Arbeitszeiten duerfen nur von zugewiesenen Mitarbeitenden erfasst werden.")

    worklog = WorkLog(ticket_id=ticket.id, employee_id=current_user.id, minutes=payload.minutes, note=payload.note)
    db.add(worklog)
    add_history(db, ticket, "arbeitszeit_erfasst", current_user, new_value=str(payload.minutes))
    db.commit()
    worklog = db.query(WorkLog).options(joinedload(WorkLog.employee)).filter(WorkLog.id == worklog.id).first()
    return WorkLogRead.model_validate(worklog)
