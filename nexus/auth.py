from datetime import timedelta
import time
import pyotp
from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache

from .models import Token


class Gate:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and request.path not in ("/otp/", "/logout/"):
            if request.session.get("second_factor") != request.user.pk:
                return redirect("/otp/")
        request.nexus_review = True
        return self.get_response(request)


@login_required
@never_cache
@transaction.atomic
def challenge(request):
    token = Token.objects.select_for_update().filter(user=request.user).first()
    if not token:
        return HttpResponse("Ask the administrator to provision your authenticator.", status=403)
    now = timezone.now()
    if token.locked_until and token.locked_until > now:
        return HttpResponse("Try again later.", status=429)
    if request.method == "POST":
        step = int(time.time()) // 30
        code = request.POST.get("code", "")
        otp = pyotp.TOTP(Fernet(settings.DATA_KEY).decrypt(bytes(token.secret)).decode())
        if step > token.last_step and code.isascii() and otp.verify(code, for_time=step * 30):
            token.last_step = step
            token.attempts = 0
            token.save()
            request.session.cycle_key()
            request.session["second_factor"] = request.user.pk
            return redirect("/")
        token.attempts += 1
        if token.attempts >= 5:
            token.locked_until = now + timedelta(minutes=15)
            token.attempts = 0
        token.save()
    return render(request, "otp.html", {"failed": request.method == "POST"})
