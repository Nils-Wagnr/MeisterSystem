from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import DepartmentEnum, RoleEnum


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    username: str
    email: str | None
    role: RoleEnum
    department: DepartmentEnum
    created_at: datetime
    is_active: bool
