import base64
from cryptography.hazmat.primitives import serialization
from .offline import issue
from datetime import timedelta
from io import BytesIO
from uuid import UUID
import qrcode
from django.conf import settings
from django.contrib.auth.decorators import login_required, permission_required
from django.core import signing
from django.core.paginator import Paginator
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from openpyxl import Workbook
from reportlab.pdfgen.canvas import Canvas
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from registry.models import Record, Event


@never_cache
@login_required
@ensure_csrf_cookie
@permission_required("registry.view_record", raise_exception=True)
def dashboard(request):
    return HttpResponse((settings.BASE_DIR / "web/out/index.html").read_bytes())


def filtered(request):
    rows = Record.objects.order_by("-updated", "-pk")
    q = request.GET.get("q", "").strip().replace("-", "")
    if q:
        if len(q) < 4 or len(q) > 32 or any(c not in "0123456789abcdefABCDEF" for c in q):
            return rows.none()
        rows = rows.filter(reference__istartswith=q.lower())
    state = request.GET.get("state")
    if state in ("active", "archived"):
        rows = rows.filter(active=state == "active")
    days = request.GET.get("days")
    if days in ("7", "30", "90"):
        rows = rows.filter(updated__gte=timezone.now()-timedelta(days=int(days)))
    return rows


@never_cache
@api_view(["GET"])
def overview(request):
    user = request.user
    if not user.has_perm("registry.view_record"):
        raise PermissionDenied
    page = Paginator(filtered(request), 10).get_page(request.GET.get("page"))
    today = timezone.localdate()
    start = today - timedelta(days=6)
    daily = dict(Event.objects.filter(timestamp__date__gte=start).exclude(action="Viewed")
                 .annotate(day=TruncDate("timestamp")).values("day").annotate(n=Count("id"))
                 .order_by().values_list("day", "n"))
    audit = user.has_perm("registry.view_event")
    return Response({
        "user": user.username, "staff": user.is_staff, "add": user.has_perm("registry.add_record"),
        "audit": audit, "page": page.number, "pages": page.paginator.num_pages,
        "total": page.paginator.count, "active": Record.objects.filter(active=True).count(),
        "archived": Record.objects.filter(active=False).count(),
        "series": [{"day": start+timedelta(days=i), "n": daily.get(start+timedelta(days=i), 0)} for i in range(7)],
        "events": list(Event.objects.values("id", "actor__username", "action", "timestamp")[:8]) if audit else [],
        "rows": [{"id": str(r.reference), "active": r.active, "rev": r.revision, "date": r.updated}
                 for r in page.object_list],
    })


@never_cache
@login_required
@permission_required(["registry.view_record", "registry.view_event"], raise_exception=True)
def report(request, kind):
    rows = list(filtered(request)[:1001])
    if len(rows) > 1000:
        return HttpResponse("Narrow filters to 1000 rows or fewer.", status=400)
    values = [(str(r.reference), "Active" if r.active else "Archived", r.revision,
               r.updated.strftime("%Y-%m-%d %H:%M")) for r in rows]
    buf = BytesIO()
    headers = ("Record reference", "Status", "Revision", "Updated UTC")
    if kind == "xlsx":
        book = Workbook()
        tab = book.active
        tab.title = "Demo registry"
        tab.append(headers)
        for row in values:
            tab.append(row)
        tab.freeze_panes = "A2"
        tab.auto_filter.ref = tab.dimensions
        for col, width in zip("ABCD", (43, 16, 12, 24)):
            tab.column_dimensions[col].width = width
        book.save(buf)
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    elif kind == "pdf":
        pdf = Canvas(buf, pagesize=(595, 842))
        pdf.setTitle("NID Nexus | Training registry")
        for i in range(0, max(1, len(values)), 29):
            pdf.setFillColorRGB(.05, .16, .24)
            pdf.setFont("Helvetica-Bold", 17)
            pdf.drawString(34, 790, "NID Nexus   /   Training registry")
            pdf.setFont("Helvetica", 10)
            pdf.drawString(34, 765, f"Fictional data only    |    {len(rows)} records    |    Page {i//29+1}")
            for j, row in enumerate([headers] + values[i:i+29]):
                pdf.setFont("Helvetica" if j else "Helvetica-Bold", 9)
                for x, value in zip((34, 280, 365, 425), row):
                    pdf.drawString(x, 730-23*j, str(value))
            pdf.showPage()
        pdf.save()
        mime = "application/pdf"
    else:
        raise Http404
    return HttpResponse(buf.getvalue(), content_type=mime,
                        headers={"Content-Disposition": f'attachment; filename="registry.{kind}"'})


@never_cache
@login_required
@permission_required("registry.view_record", raise_exception=True)
def card(request, ref):
    row = get_object_or_404(Record, reference=ref, active=True)
    signed = signing.dumps([str(ref), row.revision], salt="demo-card")
    buf = BytesIO()
    qrcode.make(request.build_absolute_uri("/verify/" + signed + "/")).save(buf, format="PNG")
    key = serialization.load_pem_private_key(settings.SIGNING_PATH.read_bytes(), password=None)
    offline = BytesIO()
    qrcode.make(issue(key, ref, row.revision)).save(offline, format="PNG")
    Event.objects.create(actor=request.user, record=row, action="Previewed")
    return render(request, "card.html", {"ref": ref, "offline": base64.b64encode(offline.getvalue()).decode(), "image": base64.b64encode(buf.getvalue()).decode()})


@never_cache
@login_required
@permission_required("registry.view_record", raise_exception=True)
def verify(request, signature):
    try:
        ref, rev = signing.loads(signature, salt="demo-card", max_age=300)
    except signing.BadSignature:
        return HttpResponse("Invalid or expired training card.", status=400)
    row = get_object_or_404(Record, reference=UUID(ref), revision=rev, active=True)
    Event.objects.create(actor=request.user, record=row, action="Verified")
    return render(request, "card.html", {"ref": ref})
