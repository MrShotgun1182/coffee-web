from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from accounts import models as accounts_models
from accounts import repositories as accounts_repositories
from accounts import services as accounts_services


def RegisterCustomerAction(mobile: str, password: str, *, referral_code="") -> accounts_models.UserModel:
    normalized = accounts_services.ValidateRegistrationService(mobile, password)
    try:
        with transaction.atomic():
            user = accounts_repositories.CreateCustomerRepository(normalized, password)
            accounts_models.CafeProfileModel.objects.create(user=user, invitation_pending=True)
            if referral_code:
                from loyalty.referrals import bind_registration
                bind_registration(user, referral_code)
            return user
    except IntegrityError as error:
        if accounts_repositories.MobileExistsRepository(normalized):
            raise ValidationError("این شماره موبایل قبلاً ثبت شده است.", code="duplicate_mobile") from error
        raise


def UpdateProfileNameAction(user: accounts_models.UserModel, full_name: str) -> None:
    accounts_repositories.UpdateNameRepository(user, full_name)


@transaction.atomic
def UpdateCafeProfileAction(user, data):
    UpdateProfileNameAction(user, data["full_name"])
    cafe_fields = {key: data[f"cafe_{key}"] for key in ("name", "landline", "mobile") if f"cafe_{key}" in data}
    if cafe_fields:
        accounts_models.CafeProfileModel.objects.update_or_create(user=user, defaults=cafe_fields)
