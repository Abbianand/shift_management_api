from datetime import datetime, date, time, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models import User, Shift
from app.utils.datetime_utils import utc_now


MAX_SHIFT_DURATION = timedelta(hours=16)


def start_shift(db: Session, user_id: int) -> Shift:

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    active_shift = db.query(Shift).filter(
        Shift.user_id == user_id,
        Shift.end_time.is_(None)
    ).first()

    if active_shift:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already has an active shift"
        )

    new_shift = Shift(
        user_id=user_id,
        start_time=utc_now(),
        end_time=None,
        is_flagged=False
    )

    try:
        db.add(new_shift)
        db.commit()
        db.refresh(new_shift)

        return new_shift

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already has an active shift"
        )


def ensure_utc(value):
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)

def end_shift(db: Session, user_id: int) -> Shift:

    active_shift = db.query(Shift).filter(
        Shift.user_id == user_id,
        Shift.end_time.is_(None)
    ).first()

    if not active_shift:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active shift found"
        )

    end_time = utc_now()

    duration = end_time - ensure_utc(active_shift.start_time)
    active_shift.end_time = end_time

    active_shift.is_flagged = duration > MAX_SHIFT_DURATION

    db.commit()
    db.refresh(active_shift)

    return active_shift


def get_active_shifts(db: Session):

    return (
        db.query(Shift, User)
        .join(User, Shift.user_id == User.id)
        .filter(Shift.end_time.is_(None))
        .order_by(Shift.start_time)
        .all()
    )



def get_shift_history(
    db: Session,
    user_id: int,
    from_date: date | None,
    to_date: date | None,
    page: int,
    limit: int
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if from_date and to_date and from_date > to_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="From date cannot be after to date"
        )

    query = db.query(Shift).filter(
        Shift.user_id == user_id
    )

    if from_date:
        start_datetime = datetime.combine(
            from_date,
            time.min,
            tzinfo=timezone.utc
        )

        query = query.filter(
            (Shift.end_time.is_(None)) |
            (Shift.end_time >= start_datetime)
        )

    if to_date:
        end_datetime = datetime.combine(
            to_date + timedelta(days=1),
            time.min,
            tzinfo=timezone.utc
        )

        query = query.filter(
            Shift.start_time < end_datetime
        )

    total = query.count()

    shifts = (
        query.order_by(Shift.start_time.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "shifts": shifts
    }




def get_user_summary(
    db: Session,
    user_id: int,
    from_date: date,
    to_date: date
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if from_date > to_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="From date cannot be after to date"
        )

    start_datetime = datetime.combine(
        from_date,
        time.min,
        tzinfo=timezone.utc
    )

    end_datetime = datetime.combine(
        to_date + timedelta(days=1),
        time.min,
        tzinfo=timezone.utc
    )

    shifts = db.query(Shift).filter(
        Shift.user_id == user_id,
        Shift.end_time.is_not(None),
        Shift.start_time < end_datetime,
        Shift.end_time > start_datetime
    ).all()

    total_seconds = 0

    for shift in shifts:
        shift_start = ensure_utc(shift.start_time)
        shift_end = ensure_utc(shift.end_time)

        # Count only the part inside the requested date range
        effective_start = max(
            shift_start,
            start_datetime
        )

        effective_end = min(
            shift_end,
            end_datetime
        )

        duration = effective_end - effective_start

        if duration.total_seconds() > 0:
            total_seconds += duration.total_seconds()

    total_hours = total_seconds / 3600

    total_shifts = len(shifts)

    average_hours = (
        total_hours / total_shifts
        if total_shifts > 0
        else 0
    )

    return {
        "user_id": user_id,
        "total_shifts": total_shifts,
        "total_hours": round(total_hours, 2),
        "average_shift_hours": round(average_hours, 2)
    }


    