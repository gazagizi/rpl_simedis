from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def get_dokter(user):
    # mengembalikan profil dokter milik user, atau None kalau user bukan dokter
    return getattr(user, 'dokter', None)


def admin_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, 'Halaman ini hanya bisa dibuka oleh admin.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper
