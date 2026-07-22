from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin

from mailing.models import Mailing
from mailing.mixins import ManagerRequiredMixin
from mailing.services import clear_statistics_cache


class ManagerMailingListView(LoginRequiredMixin, ManagerRequiredMixin, ListView):
    model = Mailing
    template_name = "mailing/manager_mailing_list.html"
    context_object_name = "mailings"

    def get_queryset(self):
        return Mailing.objects.all()


class MailingToggleStatusView(LoginRequiredMixin, ManagerRequiredMixin, View):

    def post(self, request, pk):
        mailing = get_object_or_404(Mailing, pk=pk)

        mailing.is_enabled = not mailing.is_enabled
        mailing.save(update_fields=["is_enabled"])

        clear_statistics_cache(mailing.owner)

        return redirect("mailing:manager_mailing_list")
