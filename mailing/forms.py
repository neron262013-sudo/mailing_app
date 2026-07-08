from django.forms import ModelForm
from django.forms.fields import BooleanField

from mailing.models import Recipient, Message, Mailing


class StyleFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field, BooleanField):
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = "form-control"


class RecipientForm(StyleFormMixin, ModelForm):

    class Meta:
        model = Recipient
        fields = '__all__'


class MessageForm(StyleFormMixin, ModelForm):

    class Meta:
        model = Message
        fields = '__all__'


class MailingForm(StyleFormMixin, ModelForm):
    class Meta:
        model = Mailing
        exclude = ["status"]
