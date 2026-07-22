from django.forms import ModelForm
from django.forms.fields import BooleanField
from django.utils import timezone
from django.core.exceptions import ValidationError

from mailing.models import Recipient, Message, Mailing


class StyleFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            if isinstance(field, BooleanField):
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = "form-control"
                field.widget.attrs["placeholder"] = field.label


class RecipientForm(StyleFormMixin, ModelForm):
    class Meta:
        model = Recipient
        exclude = ["owner"]
        labels = {
            "email": "Email",
            "full_name": "ФИО",
            "comment": "Комментарий",
        }


class MessageForm(StyleFormMixin, ModelForm):
    class Meta:
        model = Message
        exclude = ["owner"]
        labels = {
            "subject": "Тема письма",
            "body": "Тело письма",
        }


class MailingForm(StyleFormMixin, ModelForm):
    class Meta:
        model = Mailing
        exclude = ["status", "owner"]
        labels = {
            "start_time": "Дата начала",
            "end_time": "Дата окончания",
            "message": "Сообщение",
            "recipients": "Получатели",
        }

    def clean(self):
        cleaned_data = super().clean()

        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")

        if start_time and start_time < timezone.now():
            raise ValidationError(
                "Дата начала рассылки не может быть в прошлом."
            )

        if start_time and end_time and start_time >= end_time:
            raise ValidationError(
                "Дата начала рассылки должна быть раньше даты окончания."
            )

        return cleaned_data