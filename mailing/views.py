from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, DeleteView, ListView, UpdateView, TemplateView
from django.contrib import messages
from django.views.decorators.cache import cache_control
from django.utils.decorators import method_decorator
from django.contrib.auth.mixins import LoginRequiredMixin

from mailing.models import Recipient, Message, Mailing
from mailing.forms import RecipientForm, MessageForm, MailingForm
from mailing.services import send_mailing, get_main_statistics, get_user_statistics, clear_statistics_cache
from users.models import User


class RecipientListView(LoginRequiredMixin, ListView):
    model = Recipient
    template_name = 'mailing/recipient_list.html'
    context_object_name = 'recipients'
    ordering = ("id",)

    def get_queryset(self):
        if self.request.user.is_manager:
            return Recipient.objects.all()
        return Recipient.objects.filter(owner=self.request.user)


class RecipientCreateView(LoginRequiredMixin, CreateView):
    model = Recipient
    form_class = RecipientForm
    template_name = 'mailing/recipient_form.html'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        clear_statistics_cache(self.request.user)
        return response

    def get_success_url(self):
        return reverse("mailing:recipient_detail", args=[self.object.pk])


class RecipientDetailView(LoginRequiredMixin, DetailView):
    model = Recipient
    template_name = 'mailing/recipient_detail.html'
    context_object_name = 'recipient'

    def get_queryset(self):
        if self.request.user.is_manager:
            return Recipient.objects.all()
        return Recipient.objects.filter(owner=self.request.user)


class RecipientUpdateView(LoginRequiredMixin, UpdateView):
    model = Recipient
    form_class = RecipientForm
    template_name = 'mailing/recipient_form.html'

    def get_success_url(self):
        return reverse("mailing:recipient_detail", args=[self.object.pk])

    def get_queryset(self):
        return Recipient.objects.filter(owner=self.request.user)


class RecipientDeleteView(LoginRequiredMixin, DeleteView):
    model = Recipient
    template_name = 'mailing/recipient_confirm_delete.html'
    success_url = reverse_lazy('mailing:recipient_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        clear_statistics_cache(self.request.user)
        return response

    def get_queryset(self):
        return Recipient.objects.filter(owner=self.request.user)


class MessageListView(LoginRequiredMixin, ListView):
    model = Message
    template_name = 'mailing/message_list.html'
    context_object_name = 'messages'
    ordering = ("id",)

    def get_queryset(self):
        if self.request.user.is_manager:
            return Message.objects.all()
        return Message.objects.filter(owner=self.request.user)


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    template_name = 'mailing/message_form.html'
    form_class = MessageForm

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("mailing:message_detail", args=[self.object.pk])


class MessageDetailView(LoginRequiredMixin, DetailView):
    model = Message
    template_name = 'mailing/message_detail.html'
    context_object_name = 'message'

    def get_queryset(self):
        if self.request.user.is_manager:
            return Message.objects.all()
        return Message.objects.filter(owner=self.request.user)


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    model = Message
    form_class = MessageForm
    template_name = 'mailing/message_form.html'

    def get_success_url(self):
        return reverse("mailing:message_detail", args=[self.object.pk])

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_queryset(self):
        return Message.objects.filter(owner=self.request.user)


class MessageDeleteView(LoginRequiredMixin, DeleteView):
    model = Message
    template_name = 'mailing/message_confirm_delete.html'
    success_url = reverse_lazy('mailing:message_list')

    def get_queryset(self):
        return Message.objects.filter(owner=self.request.user)


class MailingListView(LoginRequiredMixin, ListView):
    model = Mailing
    template_name = 'mailing/mailing_list.html'
    context_object_name = 'mailings'
    ordering = ("id",)

    def get_queryset(self):
        if self.request.user.is_manager:
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=self.request.user)


class MailingCreateView(LoginRequiredMixin, CreateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        clear_statistics_cache(self.request.user)
        return response

    def get_success_url(self):
        return reverse("mailing:mailing_detail", args=[self.object.pk])

    def get_form(self, form_class=None):
        form = super().get_form(form_class)

        if not self.request.user.is_manager:
            form.fields["message"].queryset = Message.objects.filter(
                owner=self.request.user
            )
            form.fields["recipients"].queryset = Recipient.objects.filter(
                owner=self.request.user
            )

        return form


class MailingDetailView(LoginRequiredMixin, DetailView):
    model = Mailing
    template_name = 'mailing/mailing_detail.html'
    context_object_name = 'mailing'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.update_status()
        return obj

    def get_queryset(self):
        if self.request.user.is_manager:
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=self.request.user)


class MailingUpdateView(LoginRequiredMixin, UpdateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        clear_statistics_cache(self.request.user)
        return response

    def get_success_url(self):
        return reverse("mailing:mailing_detail", args=[self.object.pk])

    def get_queryset(self):
        return Mailing.objects.filter(owner=self.request.user)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)

        if not self.request.user.is_manager:
            form.fields["message"].queryset = Message.objects.filter(
                owner=self.request.user
            )
            form.fields["recipients"].queryset = Recipient.objects.filter(
                owner=self.request.user
            )

        return form


class MailingDeleteView(LoginRequiredMixin, DeleteView):
    model = Mailing
    template_name = 'mailing/mailing_confirm_delete.html'
    success_url = reverse_lazy('mailing:mailing_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        clear_statistics_cache(self.request.user)
        return response

    def get_queryset(self):
        return Mailing.objects.filter(owner=self.request.user)


class MailingSendView(LoginRequiredMixin, View):
    def post(self, request, pk):
        mailing = get_object_or_404(Mailing, pk=pk, owner=request.user)

        try:
            send_mailing(mailing)
            messages.success(request, "Рассылка успешно выполнена.")
        except ValueError as error:
            messages.error(request, str(error))

        return redirect("mailing:mailing_detail", pk=pk)


class ManagerMailingListView(LoginRequiredMixin, ListView):
    model = Mailing
    template_name = "mailing/manager_mailing_list.html"
    context_object_name = "mailings"

    def get_queryset(self):
        if not self.request.user.is_manager:
            return Mailing.objects.none()

        return Mailing.objects.all()


class MailingToggleStatusView(LoginRequiredMixin, View):

    def post(self, request, pk):
        if not request.user.is_manager:
            messages.error(
                request,
                "Нет доступа."
            )
            return redirect("mailing:mailing_list")

        mailing = get_object_or_404(
            Mailing,
            pk=pk
        )

        mailing.is_enabled = not mailing.is_enabled
        mailing.save()

        clear_statistics_cache(mailing.owner)

        if mailing.is_enabled:
            messages.success(
                request,
                "Рассылка включена."
            )
        else:
            messages.success(
                request,
                "Рассылка отключена."
            )

        return redirect(
            "mailing:manager_mailing_list"
        )


class ManagerUserListView(LoginRequiredMixin, ListView):
    model = User
    template_name = "mailing/manager_user_list.html"
    context_object_name = "users"

    def get_queryset(self):
        if not self.request.user.is_manager:
            return User.objects.none()

        return User.objects.all()


class ManagerUserToggleView(LoginRequiredMixin, View):

    def post(self, request, pk):

        if not request.user.is_manager:
            messages.error(
                request,
                "Нет доступа."
            )
            return redirect("mailing:home")

        user = get_object_or_404(
            User,
            pk=pk
        )

        if user == request.user:
            messages.error(
                request,
                "Нельзя заблокировать самого себя."
            )
            return redirect(
                "mailing:manager_user_list"
            )

        if user.is_superuser or user.is_manager:
            messages.error(
                request,
                "Нельзя заблокировать администратора или менеджера."
            )
            return redirect(
                "mailing:manager_user_list"
            )

        user.is_active = not user.is_active
        user.save()

        clear_statistics_cache(user)

        if user.is_active:
            messages.success(
                request,
                f"Пользователь {user.email} разблокирован."
            )
        else:
            messages.success(
                request,
                f"Пользователь {user.email} заблокирован."
            )

        return redirect(
            "mailing:manager_user_list"
        )


@method_decorator(cache_control(max_age=60), name="dispatch")
class HomeView(TemplateView):
    template_name = "mailing/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_main_statistics())
        return context


@method_decorator(cache_control(max_age=60), name="dispatch")
class StatisticsView(LoginRequiredMixin, TemplateView):
    template_name = "mailing/statistics.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_user_statistics(self.request.user))
        return context
