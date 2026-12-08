from django.contrib import admin

from .models import Room


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("hostel_name", "block", "room_number", "owner", "room_type", "is_available")
    list_filter = ("hostel_name", "room_type", "is_available")
    search_fields = ("hostel_name", "block", "room_number", "owner__username")
