from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from reviews.forms import ReviewForm

from .forms import GigForm
from .models import Gig


def home(request):
    query = request.GET.get("q", "").strip()
    gigs = Gig.objects.all().order_by("-id")
    if query:
        gigs = gigs.filter(title__icontains=query)
    return render(request, "home.html", {"gigs": gigs, "query": query})


@login_required
def create_gig(request):
    if not request.user.is_seller:
        return HttpResponseForbidden("Only sellers can create gigs.")

    form = GigForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        gig = form.save(commit=False)
        gig.user = request.user
        gig.save()
        return redirect("my_gigs")
    return render(request, "create_gig.html", {"form": form, "page_title": "Create Gig"})


@login_required
def edit_gig(request, id):
    gig = get_object_or_404(Gig, id=id, freelancer=request.user)
    form = GigForm(request.POST or None, request.FILES or None, instance=gig)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("my_gigs")
    return render(request, "create_gig.html", {"form": form, "page_title": "Edit Gig"})


@login_required
def delete_gig(request, id):
    gig = get_object_or_404(Gig, id=id, freelancer=request.user)
    if request.method == "POST":
        gig.delete()
        return redirect("my_gigs")
    return render(request, "delete_gig.html", {"gig": gig})


def gig_detail(request, id):
    gig = get_object_or_404(Gig, id=id)
    reviews = gig.reviews.all().select_related("reviewer")
    form = ReviewForm(request.POST or None)

    if request.method == "POST" and request.user.is_authenticated and form.is_valid():
        review = form.save(commit=False)
        review.user = request.user
        review.gig = gig
        review.save()
        return redirect("gig_detail", id=id)

    return render(
        request,
        "gig_detail.html",
        {
            "gig": gig,
            "reviews": reviews,
            "form": form,
        },
    )


@login_required
def my_gigs(request):
    gigs = Gig.objects.filter(freelancer=request.user).order_by("-id")
    return render(request, "my_gigs.html", {"gigs": gigs})
