from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from users.models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    model = User

    list_display = (
        "email",
        "is_verified",
        "is_active",
        "is_staff",
        "is_manager",
    )

    ordering = ("email",)
    search_fields = ("email",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Права",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "is_verified",
                    "is_manager",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            "Дополнительная информация",
            {
                "fields": (
                    "phone_number",
                    "country",
                    "avatar",
                    "email_token",
                )
            },
        ),
        (
            "Важные даты",
            {
                "fields": ("last_login", "date_joined")
            },
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "is_verified",
                    "is_manager",
                ),
            },
        ),
    )

    filter_horizontal = ("groups", "user_permissions")