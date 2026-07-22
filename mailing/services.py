from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from django.core.cache import cache

from mailing.models import MailingAttempt, Recipient, Mailing


def send_mailing(mailing):
    """
    Выполняет рассылку сообщений и сохраняет историю попыток.
    """

    now = timezone.now()

    # Если не подходит по таймзоне, то ошибка.
    if not (mailing.start_time <= now <= mailing.end_time):
        raise ValueError(f"Рассылку можно сделать не раньше {mailing.start_time} и не позже {mailing.end_time}")

    if not mailing.is_enabled:
        raise ValueError("Рассылка отключена менеджером.")

    attempts = []
    message = mailing.message

    # Выполняем рассылку.
    for recipient in mailing.recipients.all():
        try:
            # Сама рассылка.
            response = send_mail(
                subject=message.subject,
                message=message.body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient.email],
                fail_silently=False,
            )

            # Записываем успешную попытку.
            attempts.append(
                MailingAttempt(
                    mailing=mailing,
                    status="Успешно",
                    server_response=f"Отправлено. Ответ: {response}",
                )
            )
        # Записываем не успешную попытку.
        except Exception as error:
            attempts.append(
                MailingAttempt(
                    mailing=mailing,
                    status="Не успешно",
                    server_response=str(error),
                )
            )

    if attempts:
        MailingAttempt.objects.bulk_create(attempts)
        clear_statistics_cache(mailing.owner)

    return attempts


def get_main_statistics():
    """
    Возвращает статистику для главной страницы.
    """
    cached_statistics = cache.get("main_statistics")

    if cached_statistics is not None:
        return cached_statistics

    now = timezone.now()

    # Статус рассылки обновляется только при вызове update_status().
    # Поэтому перед подсчетом статистики обновляем статусы всех рассылок.
    # Иначе в базе могут остаться устаревшие значения.
    # Если будет много рассылок, то замедлит выполнение программы.
    # Тогда можно удалить перебор и удалить status из фильтра.
    # В этом случае будет фильтровать только по времени.
    for mailing in Mailing.objects.all():
        mailing.update_status()

    total_mailings = Mailing.objects.count()

    # Фильтруем объекты по условиям.
    active_mailings = Mailing.objects.filter(
        start_time__lte=now,    # less than or equal текущего времени.
        end_time__gte=now,      # greater than or equal текущего времени.
        status="Запущена",
    ).count()

    total_recipients = Recipient.objects.count()

    statistics = {
        "total_mailings": total_mailings,
        "active_mailings": active_mailings,
        "total_recipients": total_recipients,
    }

    cache.set(
        "main_statistics",
        statistics,
        60 * 5
    )

    return statistics


def get_user_statistics(user):
    """
    Возвращает статистику по рассылкам.
    """

    cache_key = f"user_statistics_{user.pk}"
    cached_statistics = cache.get(cache_key)

    if cached_statistics is not None:
        return cached_statistics

    successful_attempts = MailingAttempt.objects.filter(mailing__owner=user, status="Успешно").count()

    failed_attempts = MailingAttempt.objects.filter(mailing__owner=user, status="Не успешно").count()

    sent_messages = successful_attempts # Количество отправленных сообщений равно количеству успешных попыток.

    statistics = {
        "successful_attempts": successful_attempts,
        "failed_attempts": failed_attempts,
        "sent_messages": sent_messages,
    }

    cache.set(
        cache_key,
        statistics,
        60 * 5
    )

    return statistics


def clear_statistics_cache(user):
    """
    Очищает кэш статистики.
    """

    cache.delete("main_statistics")
    cache.delete(f"user_statistics_{user.pk}")
