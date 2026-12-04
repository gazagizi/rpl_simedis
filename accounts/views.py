from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.shortcuts import render, redirect


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        inputUsername = request.POST.get('username')
        inputPassword = request.POST.get('password')
        dataUser = authenticate(request, username=inputUsername, password=inputPassword)

        if dataUser is not None:
            auth_login(request, dataUser)
            return redirect('dashboard')
        messages.error(request, 'Username atau password salah!')

    return render(request, 'accounts/login.html')


def logout_view(request):
    if request.method == 'POST':
        auth_logout(request)
        messages.success(request, 'Anda sudah logout.')
    return redirect('login')
