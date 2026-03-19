from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("create/", views.create_gig, name="create_gig"),
    path("my-gigs/", views.my_gigs, name="my_gigs"),
    path("gig/<int:id>/", views.gig_detail, name="gig_detail"),
    path("gig/<int:id>/edit/", views.edit_gig, name="edit_gig"),
    path("gig/<int:id>/delete/", views.delete_gig, name="delete_gig"),
]
