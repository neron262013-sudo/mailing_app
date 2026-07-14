from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from django.views.decorators.cache import never_cache
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView

from users.apps import UsersConfig
from users.views import UserCreateView, email_verification, UserLoginView
from users.forms import UserLoginForm, UserPasswordResetForm

app_name = UsersConfig.name

urlpatterns = [
    path("login/",
         never_cache(UserLoginView.as_view(template_name="users/login.html", authentication_form=UserLoginForm, )),
         name="login"),
    path("logout/", LogoutView.as_view(next_page=reverse_lazy("users:login")), name="logout"),
    path("register/", UserCreateView.as_view(), name="register"),
    path("email-confirm/<str:email_token>/", email_verification, name="email_confirm"),
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="users/password_reset.html",
            email_template_name="users/password_reset_email.html",
            form_class=UserPasswordResetForm,
            success_url=reverse_lazy("users:password_reset_done"),
        ),
        name="password_reset",
    ),
    path("password-reset/done/",
         auth_views.PasswordResetDoneView.as_view(template_name="users/password_reset_done.html"),
         name="password_reset_done"),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="users/password_reset_confirm.html",
            success_url=reverse_lazy(
                "users:password_reset_complete"
            ),
        ),
        name="password_reset_confirm",
    ),
    path("reset/done/",
         auth_views.PasswordResetCompleteView.as_view(template_name="users/password_reset_complete.html"),
         name="password_reset_complete"),
    path(
        "email-verify-notice/",
        TemplateView.as_view(
            template_name="users/email_verify_notice.html"
        ),
        name="email_verify_notice",
    ),
]
