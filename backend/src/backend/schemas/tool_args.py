import re
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, field_validator


def _reject_bool(value):
    if isinstance(value, bool):
        raise ValueError("不接受布尔值，请使用整数")
    return value


def _normalize_status(value):
    if isinstance(value, bool):
        raise ValueError("不接受布尔值，请使用整数")
    if isinstance(value, str):
        text = value.strip()
        if text.isdigit():
            return int(text)
    return value


def _clean_keywords(value):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("keywords 必须是字符串")
    text = value.strip()
    if not text:
        return None
    if len(text) > 50:
        raise ValueError("keywords 不能超过 50 个字符")
    return text


def _normalize_date(value):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("date 必须是字符串")
    text = value.strip()
    if not text:
        return None
    text = text.replace("年", "-").replace("月", "-").replace("日", "")
    text = re.sub(r"[-/.]", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    if not re.fullmatch(r"\d{4}-\d{1,2}(-\d{1,2})?", text):
        raise ValueError("date 需为 YYYY-MM-DD 或 YYYY-MM 格式")
    parts = text.split("-")
    year = int(parts[0])
    month = int(parts[1])
    if not 1 <= month <= 12:
        raise ValueError("date 的月份需在 1-12 之间")
    if len(parts) == 3:
        day = int(parts[2])
        try:
            datetime(year, month, day)
        except ValueError as exc:
            raise ValueError("date 不是有效日期") from exc
        return f"{year:04d}-{month:02d}-{day:02d}"
    return f"{year:04d}-{month:02d}"


StrictInt = Annotated[int, BeforeValidator(_reject_bool)]
ReservationStatus = Annotated[
    Literal[0, 1, 2, 3], BeforeValidator(_normalize_status)
]


class ListOpenLabsArgs(BaseModel):
    keywords: str | None = None

    @field_validator("keywords", mode="before")
    @classmethod
    def _validate_keywords(cls, value):
        return _clean_keywords(value)


class ListLabEquipmentsArgs(BaseModel):
    lab_id: StrictInt
    keywords: str | None = None

    @field_validator("keywords", mode="before")
    @classmethod
    def _validate_keywords(cls, value):
        return _clean_keywords(value)


class GetMyReservationsArgs(BaseModel):
    status: ReservationStatus | None = None
    date: str | None = None

    @field_validator("date", mode="before")
    @classmethod
    def _validate_date(cls, value):
        return _normalize_date(value)
