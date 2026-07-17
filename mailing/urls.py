from django.urls import path

from mailing.apps import MailingConfig

from .views import (
    RecipientListView,
    RecipientCreateView,
    RecipientDeleteView,
    RecipientDetailView,
    RecipientUpdateView,
    MessageListView,
    MessageCreateView,
    MessageDeleteView,
    MessageDetailView,
    MessageUpdateView,
    MailingListView,
    MailingCreateView,
    MailingDeleteView,
    MailingDetailView,
    MailingUpdateView,
    MailingSendView,
    HomeView,
    StatisticsView,
    ManagerUserListView,
    ManagerUserToggleView,
)

from mailing.manager_views import (
    ManagerMailingListView,
    MailingToggleStatusView,
)

app_name = MailingConfig.name

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("statistics/", StatisticsView.as_view(), name="statistics"),

    path("recipient/", RecipientListView.as_view(), name="recipient_list"),
    path("recipient/create/", RecipientCreateView.as_view(), name="recipient_create"),
    path("recipient/<int:pk>/", RecipientDetailView.as_view(), name="recipient_detail"),
    path("recipient/<int:pk>/update/", RecipientUpdateView.as_view(), name="recipient_update"),
    path("recipient/<int:pk>/delete/", RecipientDeleteView.as_view(), name="recipient_delete"),

    path("message/", MessageListView.as_view(), name="message_list"),
    path("message/create/", MessageCreateView.as_view(), name="message_create"),
    path("message/<int:pk>/", MessageDetailView.as_view(), name="message_detail"),
    path("message/<int:pk>/update/", MessageUpdateView.as_view(), name="message_update"),
    path("message/<int:pk>/delete/", MessageDeleteView.as_view(), name="message_delete"),

    path("mailing/", MailingListView.as_view(), name="mailing_list"),
    path("mailing/create/", MailingCreateView.as_view(), name="mailing_create"),
    path("mailing/<int:pk>/", MailingDetailView.as_view(), name="mailing_detail"),
    path("mailing/<int:pk>/update/", MailingUpdateView.as_view(), name="mailing_update"),
    path("mailing/<int:pk>/delete/", MailingDeleteView.as_view(), name="mailing_delete"),
    path("mailing/<int:pk>/send/", MailingSendView.as_view(), name="mailing_send"),
]

urlpatterns += [
    path("manager/mailings/", ManagerMailingListView.as_view(), name="manager_mailing_list"),
    path("manager/mailing/<int:pk>/toggle/", MailingToggleStatusView.as_view(), name="mailing_toggle"),
    path("manager/users/", ManagerUserListView.as_view(), name="manager_user_list"),
    path("manager/user/<int:pk>/toggle/", ManagerUserToggleView.as_view(), name="manager_user_toggle"),
]
