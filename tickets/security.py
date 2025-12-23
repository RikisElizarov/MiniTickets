from django.http import HttpResponseForbidden

def get_role(user):
    if not user.is_authenticated:
        return None

    
    if user.is_superuser:
        return "admin"

    
    if hasattr(user, "profile"):
        return user.profile.role

    
    return "user"


def require_roles(*roles):
    def decorator(view_func):
        def _wrapped(request, *args, **kwargs):
            role = get_role(request.user)

            # Админ может всё
            if role == "admin":
                return view_func(request, *args, **kwargs)

            if role not in roles:
                return HttpResponseForbidden("Нет прав доступа")
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator
