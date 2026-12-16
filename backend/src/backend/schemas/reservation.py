import re
from datetime import datetime

from pydantic import BaseModel,ConfigDict,field_validator

class ReservationCreateRequest(BaseModel):
    """创建预约请求参数"""
    lab_id: int
    equipment_id: int|None=None
    date: str
    start_time: str
    end_time: str
    remark: str | None=None

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        text = value.strip()
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            raise ValueError("预约日期格式需为 YYYY-MM-DD")
        try:
            datetime.strptime(text, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("预约日期不是有效日期") from exc
        return text

    @field_validator("start_time", "end_time")
    @classmethod
    def validate_time(cls, value: str) -> str:
        text = value.strip()
        if not re.fullmatch(r"\d{2}:\d{2}(:\d{2})?", text):
            raise ValueError("时间格式需为 HH:mm")
        try:
            datetime.strptime(text, "%H:%M:%S" if len(text) == 8 else "%H:%M")
        except ValueError as exc:
            raise ValueError("时间不是有效时间") from exc
        return text[:5]

class ReservationResponse(BaseModel):
    """预约响应参数"""
    id: int
    user_id: int
    user_name: str|None=None
    lab_id: int
    lab_name: str|None=None
    equipment_id: int|None=None
    equipment_name: str|None=None
    type: str | None=None
    date: str
    start_time: str
    end_time: str
    remark: str | None=None
    status: int
    
    model_config = ConfigDict(from_attributes=True,)

class AuditReservationRequest(BaseModel):
    """审核预约请求参数"""
    status: int #1|2