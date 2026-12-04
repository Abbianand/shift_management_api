from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import UserCreate, UserResponse
from app.services.user_service import create_user, get_users
from datetime import date

from fastapi import Query, HTTPException

from app.schemas import ShiftHistoryResponse, ShiftSummaryResponse
from app.services.shift_service import (
    get_shift_history,
    get_user_summary,
)


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_user_api(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    return create_user(db, user_data)


@router.get(
    "/",
    response_model=list[UserResponse],
    status_code=status.HTTP_200_OK
)
def list_users(
    db: Session = Depends(get_db)
):
    return get_users(db)

@router.get(
    "/{user_id}/shifts",
    response_model=ShiftHistoryResponse
)
def user_shift_history(
    user_id: int,
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    if from_date and to_date and from_date > to_date:
        raise HTTPException(
            status_code=400,
            detail="'from' date cannot be after 'to' date"
        )

    return get_shift_history(
        db, user_id, from_date, to_date, page, limit
    )


@router.get(
    "/{user_id}/summary",
    response_model=ShiftSummaryResponse
)
def user_shift_summary(
    user_id: int,
    from_date: date = Query(alias="from"),
    to_date: date = Query(alias="to"),
    db: Session = Depends(get_db)
):
    if from_date > to_date:
        raise HTTPException(
            status_code=400,
            detail="'from' date cannot be after 'to' date"
        )

    return get_user_summary(
        db, user_id, from_date, to_date
    )