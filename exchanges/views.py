from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from rooms.models import Room
from .forms import ExchangeRequestForm
from .models import ExchangeRequest


@login_required
def send_request(request, room_id):
    target = get_object_or_404(Room, pk=room_id, is_available=True)
    offered = Room.objects.filter(owner=request.user, is_available=True).first()
    if target.owner_id == request.user.pk:
        messages.error(request, "You cannot request an exchange with your own room.")
        return redirect("rooms:detail", pk=target.pk)
    if not offered:
        messages.error(request, "List your room before sending an exchange request.")
        return redirect("rooms:create")
    existing_pair = ExchangeRequest.objects.filter(
        Q(offered_room=offered, target_room=target)
        | Q(offered_room=target, target_room=offered),
        status__in=(ExchangeRequest.Status.PENDING, ExchangeRequest.Status.ACCEPTED),
    ).exists()
    if existing_pair:
        messages.error(request, "An active exchange request already exists for these rooms.")
        return redirect("rooms:detail", pk=target.pk)
    form = ExchangeRequestForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        exchange = form.save(commit=False)
        exchange.offered_room = offered
        exchange.target_room = target
        exchange.save()
        messages.success(request, "Your exchange request has been sent.")
        return redirect("exchanges:my_requests")
    return render(request, "exchanges/request_form.html", {
        "form": form, "target": target, "offered": offered,
    })


@login_required
def my_requests(request):
    sent = ExchangeRequest.objects.filter(offered_room__owner=request.user).select_related(
        "offered_room", "target_room", "target_room__owner"
    )
    received = ExchangeRequest.objects.filter(target_room__owner=request.user).select_related(
        "offered_room", "target_room", "offered_room__owner"
    )
    all_requests = ExchangeRequest.objects.filter(
        Q(offered_room__owner=request.user) | Q(target_room__owner=request.user)
    )
    status_counts = {
        status: all_requests.filter(status=status).count()
        for status, _label in ExchangeRequest.Status.choices
    }
    return render(request, "exchanges/my_requests.html", {
        "sent": sent, "received": received, "status_counts": status_counts,
    })


@login_required
@require_POST
def update_request(request, pk, action):
    exchange = get_object_or_404(ExchangeRequest, pk=pk)
    if action == "cancel":
        if exchange.offered_room.owner_id != request.user.pk:
            messages.error(request, "You can only cancel a request you sent.")
            return redirect("exchanges:my_requests")
        if exchange.status != ExchangeRequest.Status.PENDING:
            messages.error(request, "Only pending requests can be cancelled.")
            return redirect("exchanges:my_requests")
        exchange.status = ExchangeRequest.Status.CANCELLED
    elif action in ("accept", "reject"):
        if exchange.target_room.owner_id != request.user.pk:
            messages.error(request, "Only the room owner can respond to this request.")
            return redirect("exchanges:my_requests")
        if exchange.status != ExchangeRequest.Status.PENDING:
            messages.error(request, "This request is no longer pending.")
            return redirect("exchanges:my_requests")
        if action == "accept":
            with transaction.atomic():
                locked = ExchangeRequest.objects.select_for_update().get(pk=exchange.pk)
                conflicting = ExchangeRequest.objects.filter(
                    Q(offered_room__in=(locked.offered_room, locked.target_room))
                    | Q(target_room__in=(locked.offered_room, locked.target_room)),
                    status=ExchangeRequest.Status.ACCEPTED,
                ).exclude(pk=locked.pk).exists()
                if conflicting or not locked.offered_room.is_available or not locked.target_room.is_available:
                    messages.error(request, "One of these rooms is already part of an accepted exchange.")
                    return redirect("exchanges:my_requests")
                locked.status = ExchangeRequest.Status.ACCEPTED
                locked.save(update_fields=("status", "updated_at"))
                Room.objects.filter(pk__in=(locked.offered_room_id, locked.target_room_id)).update(
                    is_available=False
                )
            messages.success(request, "Exchange accepted. Both listings are now marked unavailable.")
            return redirect("exchanges:my_requests")
        exchange.status = ExchangeRequest.Status.REJECTED
    else:
        messages.error(request, "Unknown request action.")
        return redirect("exchanges:my_requests")
    exchange.save(update_fields=("status", "updated_at"))
    messages.success(request, f"Request {exchange.get_status_display().lower()}.")
    return redirect("exchanges:my_requests")
