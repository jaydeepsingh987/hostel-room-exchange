from django.db import models


class ExchangeRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"

    offered_room = models.ForeignKey(
        "rooms.Room", on_delete=models.CASCADE, related_name="sent_exchange_requests"
    )
    target_room = models.ForeignKey(
        "rooms.Room", on_delete=models.CASCADE, related_name="received_exchange_requests"
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    message = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(offered_room=models.F("target_room")),
                name="exchange_rooms_must_differ",
            ),
        ]

    @property
    def sender(self):
        return self.offered_room.owner

    @property
    def recipient(self):
        return self.target_room.owner

    def __str__(self):
        return f"{self.offered_room} → {self.target_room} ({self.get_status_display()})"
