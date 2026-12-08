from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import StudentProfile
from rooms.forms import RoomForm
from rooms.models import Room
from .models import ExchangeRequest


class ExchangeWorkflowTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(
            username="alice", password="StrongPass123", first_name="Alice"
        )
        self.bob = User.objects.create_user(
            username="bob", password="StrongPass123", first_name="Bob"
        )
        self.carol = User.objects.create_user(
            username="carol", password="StrongPass123", first_name="Carol"
        )
        for user, university_id in (
            (self.alice, "UNI-A"), (self.bob, "UNI-B"), (self.carol, "UNI-C")
        ):
            StudentProfile.objects.create(user=user, university_id=university_id, phone="1234567890")
        self.alice_room = self.create_room(self.alice, "A-101")
        self.bob_room = self.create_room(self.bob, "B-202")

    def create_room(self, owner, number, hostel=None, room_type="double"):
        return Room.objects.create(
            owner=owner, hostel_name=hostel or f"Hostel {ord(number[0]) - ord('A') + 1}",
            block="A", room_number=number, floor=2, room_type=room_type,
            capacity=2, preferred_location="Near the library",
        )

    def test_registration_creates_student_profile_and_logs_in(self):
        response = self.client.post(reverse("accounts:register"), {
            "first_name": "New", "last_name": "Student", "username": "newstudent",
            "email": "new@example.edu", "university_id": "UNI-NEW", "phone": "9876543210",
            "password1": "1234", "password2": "1234",
        })
        self.assertRedirects(response, reverse("accounts:dashboard"))
        user = User.objects.get(username="newstudent")
        self.assertEqual(user.student_profile.university_id, "UNI-NEW")
        self.assertNotEqual(user.password, "1234")
        self.assertTrue(user.check_password("1234"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_login_and_public_pages_render(self):
        for url in (
            reverse("home"), reverse("rooms:browse"),
            reverse("accounts:login"), reverse("rooms:detail", args=[self.bob_room.pk]),
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(reverse("accounts:login"), {
            "username": "alice", "password": "StrongPass123",
        })
        self.assertRedirects(response, reverse("accounts:dashboard"))
        self.assertEqual(self.client.get(reverse("accounts:dashboard")).status_code, 200)

    def test_browse_filters_and_hides_own_rooms(self):
        self.create_room(self.carol, "C-303", hostel="Hostel 4", room_type="single")
        self.client.force_login(self.alice)
        response = self.client.get(reverse("rooms:browse"), {
            "hostel": "Hostel 4", "room_type": "single",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "C-303")
        self.assertNotContains(response, "A-101")
        self.assertNotContains(response, "B-202")

    def test_student_can_create_only_one_room_listing(self):
        self.client.force_login(self.carol)
        response = self.client.post(reverse("rooms:create"), {
            "hostel_name": "Hostel 6", "block": "C", "room_number": "C-303",
            "floor": 4, "room_type": "double", "capacity": 3,
            "preferred_location": "Near the lab", "description": "Quiet room.",
        })
        room = Room.objects.get(owner=self.carol)
        self.assertRedirects(response, reverse("rooms:detail", args=[room.pk]))
        self.assertEqual(room.capacity, 3)
        self.assertEqual(room.preferred_location, "Near the lab")
        self.assertRedirects(
            self.client.get(reverse("rooms:create")),
            reverse("rooms:edit", args=[room.pk]),
        )

    def test_room_form_rejects_unlisted_hostels_blocks_and_floors(self):
        form = RoomForm({
            "hostel_name": "Hostel 11", "block": "D", "room_number": "D-101",
            "floor": 9, "room_type": "double", "capacity": 2,
            "preferred_location": "", "description": "",
        })
        self.assertFalse(form.is_valid())
        self.assertEqual(len(Room._meta.get_field("hostel_name").choices), 10)
        self.assertIn("hostel_name", form.errors)
        self.assertIn("block", form.errors)
        self.assertIn("floor", form.errors)

    def test_request_can_be_accepted_only_by_target_owner_and_closes_rooms(self):
        self.client.force_login(self.alice)
        response = self.client.post(reverse("exchanges:send", args=[self.bob_room.pk]), {
            "message": "Would love to be closer to class."
        })
        exchange = ExchangeRequest.objects.get()
        self.assertRedirects(response, reverse("exchanges:my_requests"))
        self.assertEqual(exchange.offered_room_id, self.alice_room.pk)
        self.client.force_login(self.carol)
        self.client.post(reverse("exchanges:update", args=[exchange.pk, "accept"]))
        exchange.refresh_from_db()
        self.assertEqual(exchange.status, ExchangeRequest.Status.PENDING)
        self.client.force_login(self.bob)
        response = self.client.post(reverse("exchanges:update", args=[exchange.pk, "accept"]))
        exchange.refresh_from_db()
        self.assertEqual(exchange.status, ExchangeRequest.Status.ACCEPTED)
        self.alice_room.refresh_from_db()
        self.bob_room.refresh_from_db()
        self.assertFalse(self.alice_room.is_available)
        self.assertFalse(self.bob_room.is_available)
        self.assertRedirects(response, reverse("exchanges:my_requests"))

    def test_cannot_request_own_room_or_send_duplicate_pending_request(self):
        self.client.force_login(self.alice)
        own_response = self.client.get(reverse("exchanges:send", args=[self.alice_room.pk]))
        self.assertRedirects(own_response, reverse("rooms:detail", args=[self.alice_room.pk]))
        self.client.post(reverse("exchanges:send", args=[self.bob_room.pk]), {})
        duplicate_response = self.client.get(reverse("exchanges:send", args=[self.bob_room.pk]))
        self.assertRedirects(duplicate_response, reverse("rooms:detail", args=[self.bob_room.pk]))
        self.assertEqual(ExchangeRequest.objects.count(), 1)

    def test_sender_can_cancel_and_recipient_can_reject_pending_requests(self):
        self.client.force_login(self.alice)
        self.client.post(reverse("exchanges:send", args=[self.bob_room.pk]), {})
        first_request = ExchangeRequest.objects.get()
        self.client.post(reverse("exchanges:update", args=[first_request.pk, "cancel"]))
        first_request.refresh_from_db()
        self.assertEqual(first_request.status, ExchangeRequest.Status.CANCELLED)

        self.client.post(reverse("exchanges:send", args=[self.bob_room.pk]), {})
        second_request = ExchangeRequest.objects.exclude(pk=first_request.pk).get()
        self.client.force_login(self.bob)
        self.client.post(reverse("exchanges:update", args=[second_request.pk, "reject"]))
        second_request.refresh_from_db()
        self.assertEqual(second_request.status, ExchangeRequest.Status.REJECTED)

    def test_room_edit_is_owner_only_and_login_is_required(self):
        response = self.client.get(reverse("rooms:edit", args=[self.bob_room.pk]))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('rooms:edit', args=[self.bob_room.pk])}",
        )
        self.client.force_login(self.alice)
        response = self.client.get(reverse("rooms:edit", args=[self.bob_room.pk]))
        self.assertEqual(response.status_code, 404)
