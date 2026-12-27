from uuid import UUID

from cryptography.fernet import InvalidToken
from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .forms import Details
from .models import Event, Record


@never_cache
@login_required
@permission_required("registry.view_record", raise_exception=True)
def home(request):
    rows = Record.objects.order_by("-updated", "-pk")
    query = request.GET.get("q", "").strip()
    if query:
        try:
            rows = rows.filter(reference=UUID(query))
        except ValueError:
            rows = rows.none()
    status = request.GET.get("status", "")
    if status in ("active", "archived"):
        rows = rows.filter(active=status == "active")
    return render(request, "home.html", {
        "page": Paginator(rows, 12).get_page(request.GET.get("page")),
        "active": Record.objects.filter(active=True).count(),
        "archived": Record.objects.filter(active=False).count(),
        "q": query, "status": status,
    })


def conflict():
    return HttpResponse("Record changed. Reload before saving.", status=409)


@never_cache
@login_required
@permission_required("registry.view_record", raise_exception=True)
@transaction.atomic
def details(request, ref=None):
    creating = ref is None
    allowed = request.user.has_perm("registry.add_record" if creating else "registry.change_record")
    if not allowed and (creating or request.method == "POST"):
        raise PermissionDenied
    row = Record() if creating else get_object_or_404(Record, reference=ref)
    try:
        initial = {} if creating else dict(row.read(), revision=row.revision)
    except (InvalidToken, ValueError):
        return HttpResponse("Unable to verify record. Contact the administrator.", status=503)
    editable = allowed and row.active
    form = Details(request.POST if request.method == "POST" else None, initial=initial)
    if request.method == "POST" and not editable:
        return conflict()
    if request.method == "POST" and form.is_valid():
        fields = form.cleaned_data.copy()
        version = fields.pop("revision")
        row.seal(fields)
        if creating:
            row.save()
        elif getattr(request, "nexus_review", False):
            from nexus.workflow import propose
            return propose(request, row, version)
        elif not Record.objects.filter(pk=row.pk, revision=version, active=True).update(
                payload=row.payload, revision=version + 1, updated=now()):
            return conflict()
        Event.objects.create(record=row, actor=request.user, action="Created" if creating else "Updated")
        return redirect("details", ref=row.reference)
    if not creating:
        Event.objects.create(record=row, actor=request.user, action="Viewed")
    if not editable:
        for field in form.fields.values():
            field.disabled = True
    events = row.event_set.select_related("actor")[:20] if (
        not creating and request.user.has_perm("registry.view_event")) else []
    return render(request, "details.html", {
        "row": row, "form": form, "editable": editable, "events": events,
    })


@require_POST
@login_required
@permission_required(["registry.change_record", "registry.view_record"], raise_exception=True)
@transaction.atomic
def toggle(request, ref):
    row = get_object_or_404(Record, reference=ref)
    if request.POST.get("revision") != str(row.revision):
        return conflict()
    if not Record.objects.filter(pk=row.pk, revision=row.revision).update(
            active=not row.active, revision=row.revision + 1, updated=now()):
        return conflict()
    Event.objects.create(record=row, actor=request.user,
                         action="Archived" if row.active else "Restored")
    return redirect("home")
