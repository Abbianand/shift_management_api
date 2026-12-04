from datetime import datetime, date
from pydantic import BaseModel, ConfigDict


class ShiftStartRequest(BaseModel):
    user_id: int


class ShiftEndRequest(BaseModel):
    user_id: int


class ShiftResponse(BaseModel):
    id: int
    user_id: int
    start_time: datetime
    end_time: datetime | None
    is_flagged: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ShiftHistoryResponse(BaseModel):
    total: int
    page: int
    limit: int
    shifts: list[ShiftResponse]


class ShiftSummaryResponse(BaseModel):
    user_id: int
    total_shifts: int
    total_hours: float
    average_shift_hours: float