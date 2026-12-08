from pathlib import Path

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.http import FileResponse, Http404


class PrivateReceiptStorage(FileSystemStorage):
    def url(self, name):
        raise NotImplementedError("Receipt images are served by the authorized order view.")


def GetReceiptStorage():
    return PrivateReceiptStorage(
        location=settings.RECEIPT_ROOT, file_permissions_mode=0o600, directory_permissions_mode=0o700,
    )


def ReceiptImageResponse(receipt):
    content_types = {".jpg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
    extension = Path(receipt.image_key).suffix
    try:
        image = GetReceiptStorage().open(receipt.image_key, "rb")
    except FileNotFoundError as error:
        raise Http404 from error
    response = FileResponse(image, content_type=content_types[extension], filename=f"receipt{extension}")
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store"
    return response
