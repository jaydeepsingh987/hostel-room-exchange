from django.urls import path

from . import views

app_name = "exchanges"

urlpatterns = [
    path("", views.my_requests, name="my_requests"),
    path("send/<int:room_id>/", views.send_request, name="send"),
    path("<int:pk>/<str:action>/", views.update_request, name="update"),
]
