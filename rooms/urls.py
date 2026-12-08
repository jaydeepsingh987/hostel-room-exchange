from django.urls import path

from . import views

app_name = "rooms"

urlpatterns = [
    path("", views.browse, name="browse"),
    path("new/", views.room_create, name="create"),
    path("<int:pk>/", views.room_detail, name="detail"),
    path("<int:pk>/edit/", views.room_edit, name="edit"),
]
