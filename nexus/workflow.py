from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone
from django.views.decorators.cache import never_cache
from registry.models import Event, Record
from .models import Correction


def propose(request, row, version):
    if version != row.revision:
        return HttpResponse("Stale revision", status=409)
    Correction.objects.create(record=row, maker=request.user, version=version, payload=row.payload)
    Event.objects.create(actor=request.user, record=row, action="Proposed")
    return redirect("/reviews/")


@never_cache
@login_required
@permission_required("registry.view_record", raise_exception=True)
@transaction.atomic
def reviews(request):
    reviewer = request.user.has_perm("nexus.approve_correction")
    if request.method == "POST":
        if not request.POST.get("request", "").isdigit():
            return HttpResponse("Invalid request", status=400)
        item = get_object_or_404(Correction.objects.select_for_update(), pk=request.POST["request"])
        decision = request.POST.get("decision")
        if not reviewer or item.maker_id == request.user.pk:
            return HttpResponse("Independent reviewer required.", status=403)
        if item.state != "Pending" or decision not in ("Approved", "Rejected"):
            return HttpResponse("Invalid transition.", status=409)
        if decision == "Approved" and not Record.objects.filter(
                pk=item.record_id, active=True, revision=item.version).update(
                payload=item.payload, revision=item.version+1, updated=timezone.now()):
            return HttpResponse("Record changed. Reject this request.", status=409)
        item.state, item.reviewer = decision, request.user
        item.save()
        Event.objects.create(actor=request.user, record=item.record, action=decision)
        return redirect("/reviews/")
    rows = Correction.objects.select_related("maker", "record").order_by("-pk")
    if not reviewer:
        rows = rows.filter(maker=request.user)
    items = []
    for item in rows[:100]:
        fields = None
        if reviewer and item.state == "Pending" and item.maker_id != request.user.pk:
            item.record.payload = item.payload
            fields = item.record.read()
        items.append((item, fields))
    return render(request, "reviews.html", {"items": items})
