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


class RecipientListView(LoginRequiredMixin, ListView):
    model = Recipient
    template_name = 'recipient_list.html'
    context_object_name = 'recipients'
    ordering = ("id",)


class RecipientCreateView(LoginRequiredMixin, CreateView):
    model = Recipient
    form_class = RecipientForm
    template_name = 'recipient_form.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        clear_statistics_cache()
        return response

    def get_success_url(self):
        return reverse("mailing:recipient_detail", args=[self.object.pk])


class RecipientDetailView(LoginRequiredMixin, DetailView):
    model = Recipient
    template_name = 'recipient_detail.html'
    context_object_name = 'recipient'


class RecipientUpdateView(LoginRequiredMixin, UpdateView):
    model = Recipient
    form_class = RecipientForm
    template_name = 'recipient_form.html'

    def get_success_url(self):
        return reverse("mailing:recipient_detail", args=[self.object.pk])


class RecipientDeleteView(LoginRequiredMixin, DeleteView):
    model = Recipient
    template_name = 'recipient_confirm_delete.html'
    success_url = reverse_lazy('mailing:recipient_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        clear_statistics_cache()
        return response


class MessageListView(LoginRequiredMixin, ListView):
    model = Message
    template_name = 'message_list.html'
    context_object_name = 'messages'
    ordering = ("id",)


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    template_name = 'message_form.html'
    form_class = MessageForm

    def get_success_url(self):
        return reverse("mailing:message_detail", args=[self.object.pk])


class MessageDetailView(LoginRequiredMixin, DetailView):
    model = Message
    template_name = 'message_detail.html'
    context_object_name = 'message'


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    model = Message
    form_class = MessageForm
    template_name = 'message_form.html'

    def get_success_url(self):
        return reverse("mailing:message_detail", args=[self.object.pk])


class MessageDeleteView(LoginRequiredMixin, DeleteView):
    model = Message
    template_name = 'message_confirm_delete.html'
    success_url = reverse_lazy('mailing:message_list')


class MailingListView(LoginRequiredMixin, ListView):
    model = Mailing
    template_name = 'mailing_list.html'
    context_object_name = 'mailings'
    ordering = ("id",)


class MailingCreateView(LoginRequiredMixin, CreateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing_form.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        clear_statistics_cache()
        return response

    def get_success_url(self):
        return reverse("mailing:mailing_detail", args=[self.object.pk])


class MailingDetailView(LoginRequiredMixin, DetailView):
    model = Mailing
    template_name = 'mailing_detail.html'
    context_object_name = 'mailing'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.update_status()
        return obj


class MailingUpdateView(LoginRequiredMixin, UpdateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing_form.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        clear_statistics_cache()
        return response

    def get_success_url(self):
        return reverse("mailing:mailing_detail", args=[self.object.pk])


class MailingDeleteView(LoginRequiredMixin, DeleteView):
    model = Mailing
    template_name = 'mailing_confirm_delete.html'
    success_url = reverse_lazy('mailing:mailing_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        clear_statistics_cache()
        return response


class MailingSendView(LoginRequiredMixin, View):
    def post(self, request, pk):
        mailing = get_object_or_404(Mailing, pk=pk)

        try:
            send_mailing(mailing)
            messages.success(request, "Рассылка успешно выполнена.")
        except ValueError as error:
            messages.error(request, str(error))

        return redirect("mailing:mailing_detail", pk=pk)

@method_decorator(cache_control(max_age=60), name="dispatch")
class HomeView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_main_statistics())
        return context

@method_decorator(cache_control(max_age=60), name="dispatch")
class StatisticsView(LoginRequiredMixin, TemplateView):
    template_name = "statistics.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_user_statistics())
        return context
