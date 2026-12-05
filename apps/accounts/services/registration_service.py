from django.contrib.auth.password_validation import validate_password

from accounts import models as accounts_models


def ValidateRegistrationService(mobile: str, password: str) -> str:
    normalized = accounts_models.normalize_mobile_number(mobile)
    validate_password(password, user=accounts_models.UserModel(mobile=normalized))
    return normalized
