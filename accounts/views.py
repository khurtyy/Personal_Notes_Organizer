
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import RegistrationForm


def _safe_next_url(request, next_url):
    if next_url and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return None


def _redirect_authenticated_user(request):
    if request.user.is_authenticated:
        return redirect(_safe_next_url(request, request.GET.get('next')) or 'note_list')
    return None


def register_view(request):
    authenticated_redirect = _redirect_authenticated_user(request)
    if authenticated_redirect:
        return authenticated_redirect

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            next_url = _safe_next_url(request, request.POST.get('next'))
            return redirect(next_url or 'note_list')
    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    authenticated_redirect = _redirect_authenticated_user(request)
    if authenticated_redirect:
        return authenticated_redirect

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Welcome back!')
            next_url = _safe_next_url(request, request.POST.get('next'))
            return redirect(next_url or 'note_list')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')
