from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DepartmentEnum, TicketPriorityEnum, TicketStatusEnum
from app.schemas.user import UserRead


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5)
    department: DepartmentEnum


class TicketUpdate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5)


class TicketAssign(BaseModel):
    assigned_to_id: int


class TicketPriorityUpdate(BaseModel):
    priority: TicketPriorityEnum


class TicketStatusUpdate(BaseModel):
    status: TicketStatusEnum


class CommentCreate(BaseModel):
    text: str = Field(min_length=1)
    is_question: bool = False


class WorkLogCreate(BaseModel):
    minutes: int = Field(gt=0, le=720)
    note: str | None = None


class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    is_question: bool
    created_at: datetime
    author: UserRead


class WorkLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    minutes: int
    note: str | None
    recorded_at: datetime
    employee: UserRead


class TicketHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    action: str
    old_value: str | None
    new_value: str | None
    timestamp: datetime
    performed_by: UserRead


class TicketListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    status: TicketStatusEnum
    priority: TicketPriorityEnum
    department: DepartmentEnum
    created_at: datetime
    updated_at: datetime
    closed_at: datetime | None
    created_by: UserRead
    assigned_to: UserRead | None


class TicketDetail(TicketListItem):
    comments: list[CommentRead]
    worklogs: list[WorkLogRead]
    history: list[TicketHistoryRead]
