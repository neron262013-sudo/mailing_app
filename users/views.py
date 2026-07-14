import secrets

from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, ListView
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from django.views import View
from django.contrib.auth.views import LoginView


from users.forms import UserRegisterForm
from mailing.mixins import ManagerRequiredMixin

from django.conf import settings


User = get_user_model()


class UserCreateView(CreateView):
    template_name = 'users/register.html'
    form_class = UserRegisterForm
    success_url = reverse_lazy('users:email_verify_notice')

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False
        user.email_token = secrets.token_hex(16)
        user.save()

        host = self.request.get_host()
        url = f'http://{host}/users/email-confirm/{user.email_token}/'

        send_mail(
            subject="Подтверждение почты",
            message=f"Привет, перейди по ссылке для подтверждения почты {url}",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[user.email],
        )

        self.object = user
        return super().form_valid(form)


def email_verification(request, email_token):
    user = get_object_or_404(User, email_token=email_token)
    user.is_verified = True
    user.is_active = True
    user.email_token = None
    user.save()
    return redirect(reverse('users:login'))


class UserListView(ManagerRequiredMixin, ListView):
    model = User
    template_name = "users/user_list.html"
    context_object_name = "users"


class UserBlockView(ManagerRequiredMixin, View):

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)

        if not user.is_superuser:
            user.is_active = not user.is_active
            user.save(update_fields=["is_active"])

        return redirect("users:user_list")


class UserLoginView(LoginView):
    template_name = "users/login.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("mailing:home")

        return super().dispatch(request, *args, **kwargs)
