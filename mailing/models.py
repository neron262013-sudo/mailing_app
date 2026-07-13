from django.db import models
from django.utils import timezone

from users.models import User


class Recipient(models.Model):
    email = models.EmailField(max_length=200, verbose_name="Почта", help_text="Укажите почту", unique=True)
    full_name = models.CharField(max_length=100, verbose_name="ФИО", help_text="Укажите ваши ФИО")
    comment = models.TextField(verbose_name="Комментарий", help_text="Оставьте комментарий", null=True, blank=True)
    owner = models.ForeignKey(User, verbose_name="Владелец", on_delete=models.CASCADE)

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = "Получатель"
        verbose_name_plural = "Получатели"


class Message(models.Model):
    subject = models.CharField(max_length=100, verbose_name="Тема", help_text="Укажите тему сообщения")
    body = models.TextField(verbose_name="Сообщение", help_text="Введите ваше сообщение")
    owner = models.ForeignKey(User, verbose_name="Владелец", on_delete=models.CASCADE)

    def __str__(self):
        return self.subject

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"


class Mailing(models.Model):
    start_time = models.DateTimeField(verbose_name="Стартовое время", help_text="Укажите стартовое время рассылки")
    end_time = models.DateTimeField(verbose_name="Конечное время", help_text="Укажите время конца рассылки")
    status = models.CharField(max_length=50, verbose_name="Статус рассылки", help_text="Укажите статус рассылки", default="Создана")
    message = models.ForeignKey(Message, verbose_name="Сообщение", on_delete=models.CASCADE)
    recipients = models.ManyToManyField(Recipient, verbose_name="Получатели")
    owner = models.ForeignKey(User, verbose_name="Владелец", on_delete=models.CASCADE)
    is_enabled = models.BooleanField(default=True, verbose_name="Рассылка включена")

    def __str__(self):
        return f"Рассылка: {self.message.subject}"

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"

    def update_status(self):
        now = timezone.now()
        if now < self.start_time:
            new_status = "Создана"
        elif now > self.end_time:
            new_status = "Завершена"
        else:
            new_status = "Запущена"

        if self.status != new_status:
            self.status = new_status
            self.save(update_fields=["status"])
        return self.status


class MailingAttempt(models.Model):
    attempt_time = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50)
    server_response = models.TextField(blank=True)
    mailing = models.ForeignKey(Mailing, related_name="attempts", on_delete=models.CASCADE)

    class Meta:
        verbose_name = "Попытка"
        verbose_name_plural = "Попытки"

    def __str__(self):
        return f"{self.mailing} — {self.status}"
