from pydantic import BaseModel

from app.models.enums import DepartmentEnum


class WorkloadEntry(BaseModel):
    employee_id: int
    employee_name: str
    department: DepartmentEnum
    total_minutes: int
    ticket_count: int


class ReportSummary(BaseModel):
    scope_department: DepartmentEnum | None
    visible_open_tickets: int
    visible_closed_tickets: int
    average_completion_minutes: float | None
    average_comments_per_ticket: float
    workloads: list[WorkloadEntry]
