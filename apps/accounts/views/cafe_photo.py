from io import BytesIO

from PIL import Image, ImageOps
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from accounts.models import CafePhotoModel, UserModel


class CafePhotoForm(forms.Form):
    photo = forms.FileField(error_messages={
        "required": "ابتدا یک تصویر انتخاب کنید.",
        "empty": "فایل انتخاب‌شده خالی است.",
    })

    def clean_photo(self):
        upload = self.cleaned_data["photo"]
        if upload.size > 5 * 1024 * 1024:
            raise forms.ValidationError("حجم تصویر نباید بیشتر از ۵ مگابایت باشد.")
        try:
            with Image.open(upload, formats=["JPEG", "PNG", "WEBP"]) as image:
                if image.width * image.height > 20_000_000:
                    raise forms.ValidationError("تصویر بزرگ‌تر از ۲۰ مگاپیکسل است.")
                image.thumbnail((512, 512), Image.Resampling.LANCZOS)
                preview = ImageOps.exif_transpose(image).convert("RGBA")
                preview.info.clear()
                output = BytesIO()
                preview.save(output, "WEBP", quality=90)
                return output.getvalue()
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
            raise forms.ValidationError("یک تصویر سالم با فرمت JPG، PNG یا WebP انتخاب کنید.") from error


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def CafePhotoView(request, user_id):
    own = request.user.pk == user_id
    if not own and not (request.user.is_staff and request.user.is_active):
        raise PermissionDenied
    customer = request.user if own else get_object_or_404(UserModel, pk=user_id, is_staff=False)
    if request.method != "POST":
        photo = get_object_or_404(CafePhotoModel, user=customer)
        return HttpResponse(bytes(photo.webp), content_type="image/webp")

    form = CafePhotoForm(request.POST, request.FILES)
    if form.is_valid():
        CafePhotoModel.objects.update_or_create(user=customer, defaults={"webp": form.cleaned_data["photo"]})
        messages.success(request, "تصویر کافه ذخیره شد.", extra_tags=str(customer.pk))
    else:
        messages.error(request, form.errors["photo"][0], extra_tags=str(customer.pk))
    if own:
        return redirect(reverse("accounts:profile") + "?tab=account#cafe-photo")
    return redirect(reverse("back_office:accounts") + "?" + request.GET.urlencode() + f"#customer-{customer.pk}")
