from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    ShiftStartRequest,
    ShiftEndRequest,
    ShiftResponse,
    ShiftHistoryResponse,
    ShiftSummaryResponse,
)
from app.services.shift_service import (
    start_shift,
    end_shift,
    get_active_shifts,
    get_shift_history,
    get_user_summary,
)


router = APIRouter(
    prefix="/shifts",
    tags=["Shifts"]
)


@router.post(
    "/start",
    response_model=ShiftResponse,
    status_code=status.HTTP_201_CREATED
)
def start_shift_api(
    request: ShiftStartRequest,
    db: Session = Depends(get_db)
):
    return start_shift(db, request.user_id)


@router.post(
    "/end",
    response_model=ShiftResponse,
    status_code=status.HTTP_200_OK
)
def end_shift_api(
    request: ShiftEndRequest,
    db: Session = Depends(get_db)
):
    return end_shift(db, request.user_id)


@router.get(
    "/active",
    status_code=status.HTTP_200_OK
)
def active_shifts_api(
    db: Session = Depends(get_db)
):
    results = get_active_shifts(db)

    return [
        {
            "shift_id": shift.id,
            "user_id": user.id,
            "name": user.name,
            "email": user.email,
            "start_time": shift.start_time,
            "is_active": True
        }
        for shift, user in results
    ]

