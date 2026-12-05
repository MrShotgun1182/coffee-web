from accounts import models as accounts_models


def CreateCustomerRepository(mobile: str, password: str) -> accounts_models.UserModel:
    """Persist a customer with a hashed password."""
    return accounts_models.UserModel.objects.create_user(mobile, password)


def MobileExistsRepository(mobile: str) -> bool:
    """Return whether the canonical mobile number is already registered."""
    return accounts_models.UserModel.objects.filter(mobile=mobile).exists()


def UpdateNameRepository(user: accounts_models.UserModel, full_name: str) -> None:
    """Persist only the account name and its modification timestamp."""
    user.full_name = full_name
    user.save(update_fields=["full_name", "updated_at"])
