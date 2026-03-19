from django.urls import path

from . import views

urlpatterns = [
    path("", views.project_list, name="project_list"),
    path("create/", views.create_project, name="create_project"),
    path("<int:project_id>/", views.project_detail, name="project_detail"),
    path("apply/<int:project_id>/", views.apply_gig, name="apply_gig"),
    path("proposal/<int:proposal_id>/accept/", views.accept_proposal, name="accept_proposal"),
    path("proposal/<int:proposal_id>/reject/", views.reject_proposal, name="reject_proposal"),
]
