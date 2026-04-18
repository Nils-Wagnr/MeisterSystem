from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import Select, select
from sqlalchemy.orm import Session, joinedload

from app.models.comment import Comment
from app.models.enums import RoleEnum, TicketStatusEnum
from app.models.ticket import Ticket
from app.models.ticket_history import TicketHistory
from app.models.user import User
from app.models.worklog import WorkLog
from app.services.events import publish_event


def ticket_select_with_relations() -> Select[tuple[Ticket]]:
    return select(Ticket).options(
        joinedload(Ticket.created_by),
        joinedload(Ticket.assigned_to),
        joinedload(Ticket.comments).joinedload(Comment.author),
        joinedload(Ticket.worklogs).joinedload(WorkLog.employee),
        joinedload(Ticket.history).joinedload(TicketHistory.performed_by),
    )


def add_history(
    db: Session,
    ticket: Ticket,
    action: str,
    performed_by: User,
    old_value: str | None = None,
    new_value: str | None = None,
) -> None:
    db.add(
        TicketHistory(
            ticket=ticket,
            action=action,
            old_value=old_value,
            new_value=new_value,
            performed_by=performed_by,
        )
    )


def enforce_status_transition(ticket: Ticket, new_status: TicketStatusEnum, current_user: User) -> None:
    allowed_map = {
        TicketStatusEnum.NEU: {TicketStatusEnum.IN_KLAERUNG, TicketStatusEnum.ZUGEWIESEN},
        TicketStatusEnum.IN_KLAERUNG: {TicketStatusEnum.ZUGEWIESEN, TicketStatusEnum.ERLEDIGT},
        TicketStatusEnum.ZUGEWIESEN: {
            TicketStatusEnum.IN_KLAERUNG,
            TicketStatusEnum.IN_BEARBEITUNG,
            TicketStatusEnum.ERLEDIGT,
        },
        TicketStatusEnum.IN_BEARBEITUNG: {TicketStatusEnum.IN_KLAERUNG, TicketStatusEnum.ERLEDIGT},
        TicketStatusEnum.ERLEDIGT: set(),
    }

    if new_status == ticket.status:
        return

    if new_status not in allowed_map[ticket.status]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ungueltiger Statuswechsel von {ticket.status.value} zu {new_status.value}.",
        )

    if current_user.role == RoleEnum.WERKSTATTLEITER:
        return

    if current_user.role == RoleEnum.BEREICHSLEITER:
        if new_status != TicketStatusEnum.IN_KLAERUNG:
            raise HTTPException(status_code=403, detail="Bereichsleiter duerfen nur in Klaerung setzen.")
        return

    if current_user.role == RoleEnum.MITARBEITENDE:
        if ticket.assigned_to_id != current_user.id:
            raise HTTPException(status_code=403, detail="Nur zugewiesene Mitarbeitende duerfen den Status aendern.")
        if (ticket.status, new_status) not in {
            (TicketStatusEnum.ZUGEWIESEN, TicketStatusEnum.IN_BEARBEITUNG),
            (TicketStatusEnum.ZUGEWIESEN, TicketStatusEnum.ERLEDIGT),
            (TicketStatusEnum.IN_BEARBEITUNG, TicketStatusEnum.ERLEDIGT),
        }:
            raise HTTPException(status_code=403, detail="Dieser Statuswechsel ist fuer Mitarbeitende nicht erlaubt.")
        return

    raise HTTPException(status_code=403, detail="Keine Berechtigung fuer diesen Statuswechsel.")


def apply_closed_at(ticket: Ticket) -> None:
    ticket.closed_at = datetime.utcnow() if ticket.status == TicketStatusEnum.ERLEDIGT else None


def publish_ticket_event(event_name: str, ticket: Ticket, user: User) -> None:
    publish_event(
        event_name,
        {
            "ticket_id": ticket.id,
            "ticket_title": ticket.title,
            "department": ticket.department.value,
            "performed_by": user.username,
        },
    )
