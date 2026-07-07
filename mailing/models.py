from django.db import models


class Recipient(models.Model):
    email = models.EmailField(max_length=200, verbose_name="Почта", help_text="Укажите почту", unique=True)
    full_name = models.CharField(max_length=100, verbose_name="ФИО", help_text="Укажите ваши ФИО")
    comment = models.TextField(verbose_name="Комментарий", help_text="Оставьте комментарий", null=True, blank=True)

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = "Получатель"
        verbose_name_plural = "Получатели"


class Message(models.Model):
    subject = models.CharField(max_length=100, verbose_name="Тема", help_text="Укажите тему сообщения")
    body = models.TextField(verbose_name="Сообщение", help_text="Введите ваше сообщение")

    def __str__(self):
        return self.subject

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
