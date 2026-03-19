from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render

from gigs.models import Service
from orders.models import Contract
from projects.models import Project, Proposal


@login_required
def dashboard_view(request):
    user = request.user
    if user.is_freelancer:
        applied_projects = Proposal.objects.filter(freelancer=user).select_related("project")
        active_work = Contract.objects.filter(freelancer=user).exclude(
            status=Contract.Status.COMPLETED
        )
        total_earnings = (
            Contract.objects.filter(
                freelancer=user, status=Contract.Status.COMPLETED
            ).aggregate(total=Sum("agreed_amount"))["total"]
            or 0
        )
        context = {
            "is_freelancer_dashboard": True,
            "services": Service.objects.filter(freelancer=user).order_by("-id")[:4],
            "applied_projects": applied_projects.order_by("-created_at")[:8],
            "active_work": active_work.order_by("-created_at")[:8],
            "active_jobs_count": active_work.count(),
            "total_earnings": total_earnings,
            "completed_contracts": Contract.objects.filter(
                freelancer=user, status=Contract.Status.COMPLETED
            ).count(),
        }
    else:
        posted_projects = Project.objects.filter(client=user)
        received_bids = Proposal.objects.filter(project__client=user)
        active_contracts = Contract.objects.filter(client=user).exclude(
            status=Contract.Status.COMPLETED
        )
        context = {
            "is_freelancer_dashboard": False,
            "posted_projects": posted_projects.order_by("-created_at")[:8],
            "received_bids": received_bids.order_by("-created_at")[:8],
            "active_contracts": active_contracts.order_by("-created_at")[:8],
            "project_count": posted_projects.count(),
            "bid_count": received_bids.count(),
            "active_contract_count": active_contracts.count(),
        }
    return render(request, "dashboard.html", context)
