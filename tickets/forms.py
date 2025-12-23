from django import forms
from .models import Ticket, Comment

class TicketCreateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["title", "description", "category", "priority"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Кратко: что случилось?"}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "Опишите проблему подробнее"}),
            "category": forms.TextInput(attrs={"placeholder": "Например: Оборудование / ПО / Доступ"}),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 3, "placeholder": "Комментарий..."}),
        }
