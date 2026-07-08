import secrets

from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView
from django.core.mail import send_mail

from users.forms import UserRegisterForm
from users.models import User

from django.conf import settings



class UserCreateView(CreateView):
    template_name = 'users/register.html'
    form_class = UserRegisterForm
    success_url = reverse_lazy('users:login')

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


def email_verification(email_token):
    user = get_object_or_404(User, email_token=email_token)
    user.is_verified = True
    user.is_active = True
    user.email_token = None
    user.save()
    return redirect(reverse('users:login'))
