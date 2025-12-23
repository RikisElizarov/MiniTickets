from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    ROLE_ADMIN = "admin"
    ROLE_ASSIGNEE = "assignee"
    ROLE_USER = "user"

    ROLE_CHOICES = [
        (ROLE_ADMIN, "Администратор"),
        (ROLE_ASSIGNEE, "Исполнитель"),
        (ROLE_USER, "Пользователь"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_USER)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Ticket(models.Model):
    STATUS_NEW = "new"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_WAITING = "waiting"
    STATUS_CLOSED = "closed"

    STATUS_CHOICES = [
        (STATUS_NEW, "Новая"),
        (STATUS_IN_PROGRESS, "В работе"),
        (STATUS_WAITING, "Ожидает"),
        (STATUS_CLOSED, "Закрыта"),
    ]

    PRIORITY_LOW = "low"
    PRIORITY_MEDIUM = "medium"
    PRIORITY_HIGH = "high"

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, "Низкий"),
        (PRIORITY_MEDIUM, "Средний"),
        (PRIORITY_HIGH, "Высокий"),
    ]

    title = models.CharField("Тема", max_length=200)
    description = models.TextField("Описание")
    category = models.CharField("Категория", max_length=100)
    priority = models.CharField("Приоритет", max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tickets_created", verbose_name="Автор")
    assignee = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tickets_assigned",
        verbose_name="Исполнитель",
    )

    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    def __str__(self):
        return f"#{self.id} {self.title}"


class Comment(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="comments", verbose_name="Заявка")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор комментария")
    text = models.TextField("Текст")
    created_at = models.DateTimeField("Дата", auto_now_add=True)

    def __str__(self):
        return f"Комментарий #{self.id} к заявке #{self.ticket_id}"


class AuditLog(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="audit_logs", verbose_name="Заявка")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    action = models.CharField("Действие", max_length=255)
    created_at = models.DateTimeField("Дата", auto_now_add=True)

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d %H:%M} — {self.action}"
