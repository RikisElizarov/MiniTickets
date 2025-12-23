from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path("tickets/", views.ticket_list, name="ticket_list"),
    path("tickets/create/", views.ticket_create, name="ticket_create"),
    path("tickets/<int:ticket_id>/", views.ticket_detail, name="ticket_detail"),
    path("report/", views.report, name="report"),


    
    path("admin-only/", views.admin_only, name="admin_only"),
    path("assignee-only/", views.assignee_only, name="assignee_only"),
]
