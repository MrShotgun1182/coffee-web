from django import forms
from django.contrib.admin.helpers import ActionForm
from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import Audit, Enrollment, Season
from .services import publish, review


@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ("__str__", "starts_at", "ends_at", "prize_budget", "published_at")
    readonly_fields = ("starts_at", "ends_at", "published_at", "snapshot")
    actions = ("publish_selected",)

    def has_change_permission(self, request, obj=None):
        return not (obj and obj.published_at) and super().has_change_permission(request, obj)


    def has_publish_permission(self, request):
        return request.user.has_perm("loyalty.publish_season")

    @admin.action(permissions=["publish"], description="انتشار فصل‌های انتخاب‌شده")
    def publish_selected(self, request, queryset):
        for season in queryset:
            try:
                publish(request.user, season.pk)
            except ValidationError as error:
                self.message_user(request, " ".join(error.messages), messages.ERROR)
            else:
                self.message_user(request, f"فصل {season} منتشر شد.")

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        Audit.objects.create(actor=request.user, season=obj, action="edited" if change else "created")


    def has_delete_permission(self, request, obj=None):
        return False


class ReviewForm(ActionForm):
    cafe_key = forms.CharField(label="شناسه ثابت کافه برای تأیید", required=False, max_length=150)
    rejection = forms.CharField(label="دلیل رد درخواست", required=False)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("__str__", "season", "profile__name", "profile__mobile", "profile__landline",
                    "cafe_key", "approved_at", "rejected_at")
    list_filter = ("season",)
    search_fields = ("profile__name", "profile__mobile", "profile__landline", "cafe_key")
    action_form = ReviewForm
    actions = ("review_request",)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_review_permission(self, request):
        return request.user.has_perm("loyalty.review_enrollment")

    @admin.action(permissions=["review"], description="بررسی یک درخواست عضویت")
    def review_request(self, request, queryset):
        key = request.POST.get("cafe_key", "").strip()
        reason = request.POST.get("rejection", "").strip()
        if queryset.count() != 1 or bool(key) == bool(reason):
            self.message_user(request, "یک درخواست و فقط شناسه کافه یا دلیل رد را وارد کنید.", messages.ERROR)
            return
        try:
            review(request.user, queryset.get().pk, cafe_key=key, rejection=reason)
        except ValidationError as error:
            self.message_user(request, " ".join(error.messages), messages.ERROR)
        else:
            self.message_user(request, "نتیجه بررسی ثبت شد.")
