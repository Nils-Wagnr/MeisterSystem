from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.enums import RoleEnum
from app.models.user import User
from app.schemas.user import UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserRead])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[UserRead]:
    query = db.query(User).filter(User.department == current_user.department, User.is_active.is_(True))
    if current_user.role == RoleEnum.MEISTER:
        query = query.filter(User.id == current_user.id)
    return [UserRead.model_validate(user) for user in query.order_by(User.name.asc()).all()]
