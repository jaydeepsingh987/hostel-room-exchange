from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from exchanges.models import ExchangeRequest
from .forms import RoomForm
from .models import BLOCK_CHOICES, FLOOR_CHOICES, HOSTEL_CHOICES, Room


def home(request):
    featured_rooms = Room.objects.filter(is_available=True).select_related("owner")[:3]
    return render(request, "home.html", {"featured_rooms": featured_rooms})


def browse(request):
    rooms = Room.objects.filter(is_available=True).select_related("owner")
    if request.user.is_authenticated:
        rooms = rooms.exclude(owner=request.user)
    hostel = request.GET.get("hostel", "").strip()
    block = request.GET.get("block", "").strip()
    floor = request.GET.get("floor", "").strip()
    room_type = request.GET.get("room_type", "").strip()
    search = request.GET.get("q", "").strip()
    if hostel in {value for value, _label in HOSTEL_CHOICES}:
        rooms = rooms.filter(hostel_name=hostel)
    if block in {value for value, _label in BLOCK_CHOICES}:
        rooms = rooms.filter(block=block)
    if floor.isdigit() and int(floor) in {value for value, _label in FLOOR_CHOICES}:
        rooms = rooms.filter(floor=int(floor))
    if room_type in Room.RoomType.values:
        rooms = rooms.filter(room_type=room_type)
    if search:
        rooms = rooms.filter(
            Q(hostel_name__icontains=search) | Q(block__icontains=search)
            | Q(preferred_location__icontains=search) | Q(description__icontains=search)
        )
    return render(request, "rooms/browse.html", {
        "rooms": rooms,
        "filters": request.GET,
        "hostels": HOSTEL_CHOICES,
        "blocks": BLOCK_CHOICES,
        "floors": FLOOR_CHOICES,
    })


def room_detail(request, pk):
    room = get_object_or_404(Room.objects.select_related("owner"), pk=pk)
    can_request = (
        request.user.is_authenticated and room.owner_id != request.user.pk
        and Room.objects.filter(owner=request.user, is_available=True).exists()
    )
    has_pending = False
    if request.user.is_authenticated:
        has_pending = ExchangeRequest.objects.filter(
            offered_room__owner=request.user, target_room=room,
            status=ExchangeRequest.Status.PENDING,
        ).exists()
    return render(request, "rooms/detail.html", {
        "room": room, "can_request": can_request, "has_pending": has_pending,
    })


@login_required
def room_create(request):
    existing_room = Room.objects.filter(owner=request.user).first()
    if existing_room:
        messages.info(request, "You already have a room listing. Edit it to update your details.")
        return redirect("rooms:edit", pk=existing_room.pk)
    form = RoomForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        room = form.save(commit=False)
        room.owner = request.user
        try:
            room.save()
        except IntegrityError:
            form.add_error(None, "This hostel, block and room number is already listed.")
        else:
            messages.success(request, "Your room is now listed.")
            return redirect("rooms:detail", pk=room.pk)
    return render(request, "rooms/room_form.html", {"form": form, "title": "List your room"})


@login_required
def room_edit(request, pk):
    room = get_object_or_404(Room, pk=pk, owner=request.user)
    form = RoomForm(request.POST or None, instance=room)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your room details were updated.")
        return redirect("rooms:detail", pk=room.pk)
    return render(request, "rooms/room_form.html", {"form": form, "title": "Edit your room"})
