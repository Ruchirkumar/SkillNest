from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from orders.models import Contract
from .forms import ProjectForm
from .models import Project, Proposal


def project_list(request):
    query = request.GET.get("q", "").strip()
    projects = Project.objects.select_related("client")
    if query:
        projects = projects.filter(title__icontains=query)
    return render(request, "projects/project_list.html", {"projects": projects, "query": query})


def project_detail(request, project_id):
    project = get_object_or_404(Project.objects.select_related("client"), id=project_id)
    proposals = Proposal.objects.filter(project=project).select_related("freelancer")
    has_applied = (
        request.user.is_authenticated
        and Proposal.objects.filter(project=project, freelancer=request.user).exists()
    )
    return render(
        request,
        "projects/project_detail.html",
        {"project": project, "has_applied": has_applied, "proposals": proposals},
    )


@login_required
def create_project(request):
    if request.user.is_freelancer:
        return HttpResponseForbidden("Only clients can create projects.")

    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.client = request.user
        project.save()
        return redirect("project_detail", project_id=project.id)
    return render(request, "projects/create_project.html", {"form": form})


@login_required
def apply_gig(request, project_id):
    if not request.user.is_freelancer:
        return HttpResponseForbidden("Only freelancers can apply to projects.")

    project = get_object_or_404(Project, id=project_id)
    if request.method == "POST":
        cover_letter = request.POST.get("cover_letter", "").strip()
        Proposal.objects.get_or_create(
            freelancer=request.user,
            project=project,
            defaults={
                "proposal_text": cover_letter or "I would like to work on this project.",
                "proposed_price": project.budget_min or 0,
                "delivery_time_days": 7,
            },
        )
        return redirect("project_detail", project_id=project.id)
    return render(request, "projects/apply_gig.html", {"project": project})


@login_required
def accept_proposal(request, proposal_id):
    proposal = get_object_or_404(
        Proposal.objects.select_related("project", "freelancer", "project__client"),
        id=proposal_id,
    )
    project = proposal.project

    if request.user != project.client:
        return HttpResponseForbidden("Only the project client can accept proposals.")

    if request.method == "POST":
        with transaction.atomic():
            proposal.status = Proposal.Status.ACCEPTED
            proposal.save(update_fields=["status", "updated_at"])

            Proposal.objects.filter(project=project).exclude(id=proposal.id).update(
                status=Proposal.Status.REJECTED
            )

            project.assigned_freelancer = proposal.freelancer
            project.status = Project.Status.ASSIGNED
            project.save(update_fields=["assigned_freelancer", "status", "updated_at"])

            Contract.objects.get_or_create(
                proposal=proposal,
                defaults={
                    "client": project.client,
                    "freelancer": proposal.freelancer,
                    "project": project,
                    "title": project.title,
                    "scope": proposal.proposal_text,
                    "agreed_amount": proposal.proposed_price,
                    "due_date": project.deadline,
                    "status": Contract.Status.PENDING,
                },
            )

        messages.success(request, "Proposal accepted and contract created.")
    return redirect("project_detail", project_id=project.id)


@login_required
def reject_proposal(request, proposal_id):
    proposal = get_object_or_404(
        Proposal.objects.select_related("project", "project__client"), id=proposal_id
    )
    project = proposal.project

    if request.user != project.client:
        return HttpResponseForbidden("Only the project client can reject proposals.")

    if request.method == "POST":
        proposal.status = Proposal.Status.REJECTED
        proposal.save(update_fields=["status", "updated_at"])
        messages.info(request, "Proposal rejected.")
    return redirect("project_detail", project_id=project.id)
