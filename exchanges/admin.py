from django.contrib import admin

from .models import ExchangeRequest


@admin.register(ExchangeRequest)
class ExchangeRequestAdmin(admin.ModelAdmin):
    list_display = ("offered_room", "target_room", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("offered_room__owner__username", "target_room__owner__username")
