from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from mailing.models import MailingAttempt


def send_mailing(mailing):
    """
    Выполняет рассылку сообщений и сохраняет историю попыток.
    """

    now = timezone.now()

    if not (mailing.start_time <= now <= mailing.end_time):
        raise ValueError(f"Рассылку можно сделать не раньше {mailing.start_time} и не позже {mailing.end_time}")

    attempts = []
    message = mailing.message

    for recipient in mailing.recipients.all():
        try:
            response = send_mail(
                subject=message.subject,
                message=message.body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient.email],
                fail_silently=False,
            )

            attempts.append(
                MailingAttempt(
                    mailing=mailing,
                    status="Успешно",
                    server_response=f"Отправлено. Ответ: {response}",
                )
            )

        except Exception as error:
            attempts.append(
                MailingAttempt(
                    mailing=mailing,
                    status="Не успешно",
                    server_response=str(error),
                )
            )

    MailingAttempt.objects.bulk_create(attempts)

    return attempts



