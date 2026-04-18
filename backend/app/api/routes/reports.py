from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.enums import RoleEnum, TicketStatusEnum
from app.models.ticket import Ticket
from app.models.user import User
from app.models.worklog import WorkLog
from app.schemas.report import ReportSummary, WorkloadEntry

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/summary", response_model=ReportSummary)
def get_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ReportSummary:
    ticket_query = db.query(Ticket)
    scope_department = None

    if current_user.role in {RoleEnum.WERKSTATTLEITER, RoleEnum.BEREICHSLEITER}:
        ticket_query = ticket_query.filter(Ticket.department == current_user.department)
        scope_department = current_user.department
    elif current_user.role == RoleEnum.MITARBEITENDE:
        ticket_query = ticket_query.filter(Ticket.assigned_to_id == current_user.id)
    elif current_user.role == RoleEnum.MEISTER:
        ticket_query = ticket_query.filter(Ticket.created_by_id == current_user.id)

    visible_tickets = ticket_query.options(
        joinedload(Ticket.worklogs),
        joinedload(Ticket.comments),
        joinedload(Ticket.assigned_to),
    ).all()
    open_tickets = [ticket for ticket in visible_tickets if ticket.status != TicketStatusEnum.ERLEDIGT]
    closed_tickets = [ticket for ticket in visible_tickets if ticket.status == TicketStatusEnum.ERLEDIGT]

    completion_minutes: list[float] = []
    for ticket in closed_tickets:
        if ticket.closed_at:
            delta = ticket.closed_at - ticket.created_at
            completion_minutes.append(delta.total_seconds() / 60)

    workload_query = db.query(WorkLog).join(User, WorkLog.employee_id == User.id)
    if scope_department:
        workload_query = workload_query.filter(User.department == scope_department)
    elif current_user.role == RoleEnum.MITARBEITENDE:
        workload_query = workload_query.filter(WorkLog.employee_id == current_user.id)
    elif current_user.role == RoleEnum.MEISTER:
        workload_query = workload_query.filter(WorkLog.ticket_id.in_([ticket.id for ticket in visible_tickets] or [-1]))

    workload_rows = workload_query.options(joinedload(WorkLog.employee)).all()
    workload_map: dict[int, WorkloadEntry] = {}
    ticket_per_employee: dict[int, set[int]] = {}

    for row in workload_rows:
        if row.employee_id not in workload_map:
            workload_map[row.employee_id] = WorkloadEntry(
                employee_id=row.employee_id,
                employee_name=row.employee.name,
                department=row.employee.department,
                total_minutes=0,
                ticket_count=0,
            )
            ticket_per_employee[row.employee_id] = set()

        workload_map[row.employee_id].total_minutes += row.minutes
        ticket_per_employee[row.employee_id].add(row.ticket_id)

    for employee_id, tickets in ticket_per_employee.items():
        workload_map[employee_id].ticket_count = len(tickets)

    average_comments = sum(len(ticket.comments) for ticket in visible_tickets) / len(visible_tickets) if visible_tickets else 0.0

    return ReportSummary(
        scope_department=scope_department,
        visible_open_tickets=len(open_tickets),
        visible_closed_tickets=len(closed_tickets),
        average_completion_minutes=(sum(completion_minutes) / len(completion_minutes)) if completion_minutes else None,
        average_comments_per_ticket=round(average_comments, 2),
        workloads=sorted(workload_map.values(), key=lambda item: item.total_minutes, reverse=True),
    )
