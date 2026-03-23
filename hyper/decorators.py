from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from . models import Registration

def role_required(role):
    def decorator(view_func):
        @login_required(login_url='login')
        def _wrapped_view(request, *args, **kwargs):
            reg = Registration.objects.filter(user=request.user).first()
            if not reg or reg.user_role != role:
                return redirect('login')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
