import re
from typing import Any
from pydantic import BaseModel, Field, field_validator


def fix_phone(phone: str):
    if not phone.startswith("+"):
        phone = "+" + phone
    # удалить все символы кроме + и цифр
    phone = re.sub(r'[^0-9\+]', "", phone)
    return phone


class AddressModel(BaseModel):
    # max количество цифр в номере 15, но возможно с фронта придет номер с доп.символами
    phone: str = Field(max_length=20)
    address: dict[str, Any]

    @field_validator('phone')
    def standartize_phone_number(cls, val: str | None) -> str:
        if val and isinstance(val, str):
            if not val.startswith("+"):
                raise ValueError("Phone number must begin with +")
            val = fix_phone(val)
        return val
