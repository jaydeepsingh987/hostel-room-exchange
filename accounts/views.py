from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from exchanges.models import ExchangeRequest
from rooms.models import Room
from .forms import ProfileForm, RegistrationForm


def register(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your student account is ready.")
        return redirect("accounts:dashboard")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request):
    rooms = Room.objects.filter(owner=request.user)
    sent = ExchangeRequest.objects.filter(offered_room__owner=request.user)
    received = ExchangeRequest.objects.filter(target_room__owner=request.user)
    return render(request, "accounts/dashboard.html", {
        "rooms": rooms,
        "sent_count": sent.filter(status=ExchangeRequest.Status.PENDING).count(),
        "received_count": received.filter(status=ExchangeRequest.Status.PENDING).count(),
        "recent_requests": (sent | received).select_related(
            "offered_room", "target_room", "offered_room__owner", "target_room__owner"
        ).distinct().order_by("-created_at")[:5],
    })


@login_required
def profile(request):
    current = {
        "first_name": request.user.first_name,
        "last_name": request.user.last_name,
        "email": request.user.email,
        "phone": request.user.student_profile.phone,
    }
    form = ProfileForm(request.POST or None, user=request.user, initial=current)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile was updated.")
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"form": form})
