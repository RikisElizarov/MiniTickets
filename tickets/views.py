from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponseForbidden
from django.db.models import Q

from .models import Ticket, Comment, AuditLog
from .forms import TicketCreateForm, CommentForm
from .security import get_role, require_roles
from django.db.models import Count


def _log(ticket: Ticket, user: User, action: str):
    AuditLog.objects.create(ticket=ticket, user=user, action=action)


@login_required
def home(request):
    
    return redirect("ticket_list")


@login_required
def ticket_list(request):
    role = get_role(request.user)

    
    status = request.GET.get("status", "").strip()
    q = request.GET.get("q", "").strip()

    qs = Ticket.objects.all().order_by("-created_at")

    
    if role == "user":
        qs = qs.filter(author=request.user)
    elif role == "assignee":
        qs = qs.filter(assignee=request.user)
    

    if status:
        qs = qs.filter(status=status)

    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(category__icontains=q))

    return render(
        request,
        "tickets/ticket_list.html",
        {
            "role": role,
            "tickets": qs,
            "status": status,
            "q": q,
            "status_choices": Ticket.STATUS_CHOICES,
        },
    )


@login_required
@require_roles("user", "admin")
def ticket_create(request):
    role = get_role(request.user)

    if request.method == "POST":
        form = TicketCreateForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.author = request.user
            ticket.save()
            _log(ticket, request.user, "Создана заявка")
            return redirect("ticket_detail", ticket_id=ticket.id)
    else:
        form = TicketCreateForm()

    return render(request, "tickets/ticket_create.html", {"form": form, "role": role})


@login_required
def ticket_detail(request, ticket_id: int):
    role = get_role(request.user)
    ticket = get_object_or_404(Ticket, id=ticket_id)

   
    if role == "user" and ticket.author_id != request.user.id:
        return HttpResponseForbidden("Нет прав доступа")
    if role == "assignee" and ticket.assignee_id != request.user.id:
        return HttpResponseForbidden("Нет прав доступа")
    

    comment_form = CommentForm()

    if request.method == "POST":
        action_type = request.POST.get("action_type")

        
        if action_type == "add_comment":
            comment_form = CommentForm(request.POST)
            if comment_form.is_valid():
                c = comment_form.save(commit=False)
                c.ticket = ticket
                c.user = request.user
                c.save()
                _log(ticket, request.user, "Добавлен комментарий")
                return redirect("ticket_detail", ticket_id=ticket.id)

       
        if action_type == "change_status":
            if role not in ("assignee", "admin"):
                return HttpResponseForbidden("Нет прав доступа")

            new_status = request.POST.get("new_status")
            valid_statuses = {s for s, _ in Ticket.STATUS_CHOICES}
            if new_status in valid_statuses and new_status != ticket.status:
                old = ticket.status
                ticket.status = new_status
                ticket.save()
                _log(ticket, request.user, f"Статус изменён: {old} → {new_status}")
                return redirect("ticket_detail", ticket_id=ticket.id)

        
        if action_type == "assign_assignee":
            if role != "admin":
                return HttpResponseForbidden("Нет прав доступа")

            assignee_id = request.POST.get("assignee_id")
            if assignee_id:
                new_assignee = get_object_or_404(User, id=assignee_id)
                old_id = ticket.assignee_id
                ticket.assignee = new_assignee
                ticket.save()
                if old_id != new_assignee.id:
                    _log(ticket, request.user, f"Назначен исполнитель: {new_assignee.username}")
                return redirect("ticket_detail", ticket_id=ticket.id)

    
    all_users = User.objects.all().order_by("username") if role == "admin" else []

    return render(
        request,
        "tickets/ticket_detail.html",
        {
            "role": role,
            "ticket": ticket,
            "comment_form": comment_form,
            "comments": ticket.comments.select_related("user").order_by("-created_at"),
            "audit_logs": ticket.audit_logs.select_related("user").order_by("-created_at"),
            "status_choices": Ticket.STATUS_CHOICES,
            "all_users": all_users,
        },
    )




@login_required
@require_roles("admin")
def admin_only(request):
    return render(request, "tickets/admin_only.html", {"role": get_role(request.user)})


@login_required
@require_roles("assignee")
def assignee_only(request):
    
    return render(request, "tickets/assignee_only.html", {"role": get_role(request.user)})

@login_required
@require_roles("admin")
def report(request):
    from django.db.models import Count  

@login_required
@require_roles("admin")
def report(request):
    
    status_map = dict(Ticket.STATUS_CHOICES)

    
    raw_by_status = (
        Ticket.objects.values("status")
        .annotate(cnt=Count("id"))
        .order_by("status")
    )

    
    by_status = []
    for row in raw_by_status:
        by_status.append({
            "status": row["status"],
            "status_name": status_map.get(row["status"], row["status"]),
            "cnt": row["cnt"],
        })

    
    by_category = (
        Ticket.objects.values("category")
        .annotate(cnt=Count("id"))
        .order_by("category")
    )

    return render(request, "tickets/report.html", {
        "role": get_role(request.user),
        "by_status": by_status,
        "by_category": by_category,
    })
