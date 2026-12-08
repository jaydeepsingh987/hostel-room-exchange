from django.conf import settings
from django.db import models


HOSTEL_CHOICES = tuple(
    (f"Hostel {number}", f"Hostel {number}") for number in range(1, 11)
)
BLOCK_CHOICES = (("A", "Block A"), ("B", "Block B"), ("C", "Block C"))
FLOOR_CHOICES = tuple((floor, str(floor)) for floor in range(1, 9))


class Room(models.Model):
    class RoomType(models.TextChoices):
        SINGLE = "single", "Single"
        DOUBLE = "double", "Double sharing"
        TRIPLE = "triple", "Triple sharing"
        SUITE = "suite", "Suite"

    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="room"
    )
    hostel_name = models.CharField(max_length=100, choices=HOSTEL_CHOICES)
    block = models.CharField(max_length=1, choices=BLOCK_CHOICES)
    room_number = models.CharField(max_length=20)
    floor = models.PositiveSmallIntegerField(choices=FLOOR_CHOICES)
    room_type = models.CharField(max_length=12, choices=RoomType.choices)
    capacity = models.PositiveSmallIntegerField(default=2)
    preferred_location = models.CharField(max_length=120, blank=True)
    description = models.TextField(max_length=800, blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(hostel_name__in=[value for value, _label in HOSTEL_CHOICES]),
                name="room_hostel_is_allowed",
            ),
            models.CheckConstraint(
                condition=models.Q(block__in=[value for value, _label in BLOCK_CHOICES]),
                name="room_block_is_allowed",
            ),
            models.CheckConstraint(
                condition=models.Q(floor__gte=1, floor__lte=8),
                name="room_floor_is_between_1_and_8",
            ),
            models.UniqueConstraint(
                fields=("hostel_name", "block", "room_number"),
                name="unique_hostel_block_room",
            ),
        ]

    def __str__(self):
        return f"{self.hostel_name}, {self.block} · {self.room_number}"
