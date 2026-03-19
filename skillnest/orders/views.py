from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from gigs.models import Service

from .forms import OrderCreateForm, OrderMessageForm, OrderStatusForm
from .models import Contract
from .utils import user_can_access_order


@login_required
def place_order(request, gig_id):
    service = get_object_or_404(Service, id=gig_id)
    if request.user == service.freelancer:
        messages.error(request, "You cannot start a contract on your own service.")
        return redirect("gig_detail", id=service.id)

    form = OrderCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        contract = form.save(commit=False)
        contract.client = request.user
        contract.freelancer = service.freelancer
        contract.service = service
        contract.title = service.title
        contract.agreed_amount = service.price
        contract.save()
        messages.success(request, "Contract created successfully.")
        return redirect("order_detail", order_id=contract.id)
    return render(request, "orders/place_order.html", {"service": service, "form": form})


@login_required
def order_list(request):
    if request.user.is_freelancer:
        orders = Contract.objects.filter(freelancer=request.user).select_related(
            "service", "client"
        )
    else:
        orders = Contract.objects.filter(client=request.user).select_related(
            "service", "freelancer"
        )
    return render(request, "orders/order_list.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Contract.objects.select_related("service", "client", "freelancer"), id=order_id
    )
    if not user_can_access_order(request.user, order):
        return HttpResponseForbidden("You do not have permission to view this contract.")

    message_form = OrderMessageForm(request.POST or None)
    status_form = OrderStatusForm(request.POST or None, instance=order)

    if request.method == "POST":
        if "send_message" in request.POST and message_form.is_valid():
            msg = message_form.save(commit=False)
            msg.contract = order
            msg.sender = request.user
            msg.save()
            return redirect("order_detail", order_id=order.id)

        if (
            "update_status" in request.POST
            and request.user == order.freelancer
            and status_form.is_valid()
        ):
            status_form.save()
            messages.success(request, "Contract status updated.")
            return redirect("order_detail", order_id=order.id)

    context = {
        "order": order,
        "messages_list": order.messages.select_related("sender"),
        "message_form": message_form,
        "status_form": status_form,
    }
    return render(request, "orders/order_detail.html", context)


@login_required
def start_service_chat(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    if request.user == service.freelancer:
        messages.error(request, "You cannot chat with yourself on your own service.")
        return redirect("gig_detail", id=service.id)

    contract, created = Contract.objects.get_or_create(
        client=request.user,
        freelancer=service.freelancer,
        service=service,
        status=Contract.Status.PENDING,
        defaults={
            "title": f"Chat: {service.title}",
            "scope": "Initial service inquiry chat.",
            "agreed_amount": service.price,
        },
    )
    if created:
        messages.success(request, "Chat started with freelancer.")
    return redirect("order_detail", order_id=contract.id)
