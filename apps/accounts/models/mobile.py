import re

from django.core.exceptions import ValidationError


def normalize_mobile_number(value: str) -> str:
    number = value.strip().translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
    if re.fullmatch(r"09[0-9]{9}", number):
        number = "+98" + number[1:]
    if not re.fullmatch(r"\+989[0-9]{9}", number):
        raise ValidationError("شماره موبایل معتبر ایران را وارد کنید.", code="invalid_mobile")
    return number
