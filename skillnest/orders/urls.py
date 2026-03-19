from django.urls import path

from . import views

urlpatterns = [
    path("", views.order_list, name="order_list"),
    path("place/<int:gig_id>/", views.place_order, name="place_order"),
    path("service-chat/<int:service_id>/", views.start_service_chat, name="start_service_chat"),
    path("<int:order_id>/", views.order_detail, name="order_detail"),
]
