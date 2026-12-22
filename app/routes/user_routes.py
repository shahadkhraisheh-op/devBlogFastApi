from typing import Annotated
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    Path,
    Security
)
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth_schemas import UserRead, ApproveRequest
from app.core.dependencies import require_admin
from app.models.users import User
from app.repositories import user_repository
from app.services import user_service
from app.core.dependencies import require_admin
from typing import Literal



Role = Literal["admin", "user","author"]


router = APIRouter(
    prefix="/admin/users",
    tags=["User Management"],
    dependencies=[Depends(require_admin)]
)


UserId = Annotated[
    int,
    Path(gt=0, le=2147483647)
]


@router.get(
    "",
    response_model=list[UserRead],
     dependencies=[
       Security(
            require_admin,
            scopes=["user:read"]
        )
    ]
)
def get_users(
    db: Session = Depends(get_db)
):
    return user_repository.get_all_users(db)


def decide(
    db: Session,
    user_id: int,
    role: Role
):
    try:
        return user_service.change_pending_status(
            db,
            user_id,
            role
        )

    except user_service.UserNotFound as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except user_service.UserConflict as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error


@router.patch(
    "/{user_id}/approve",
    response_model=UserRead
)
def approve_user(
    user_id: UserId,
    payload: ApproveRequest,
    db: Session = Depends(get_db)
):
    return decide(
        db,
        user_id,
        payload.role
    )


@router.patch(
    "/{user_id}/reject",
    response_model=UserRead,
        dependencies=[
        Security(
            require_admin,
            scopes=["user:reject"]
        )
    ]
)
def reject_user(
    user_id: UserId,
    db: Session = Depends(get_db)
):
    return decide(
        db,
        user_id,
        None
    )


@router.delete(
    "/{user_id}",
    status_code=204,
    response_class=Response,
        dependencies=[
        Security(
            require_admin,
            scopes=["user:delete"]
        )
    ]
)
def delete_user(
    user_id: UserId,

    db: Session = Depends(get_db),

    current_admin: User = Depends(
        require_admin
    )
):
    try:
        user_service.delete_user_db(
            db,
            user_id,
            current_admin.id
        )

    except user_service.UserNotFound as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except user_service.UserDeletionNotAllowed as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        ) from error

    return Response(status_code=204)