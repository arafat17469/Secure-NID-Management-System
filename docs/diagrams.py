"""Generate the three standalone Windows architecture sheets."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

root = Path(__file__).parent
ink, sea, light = "#132F49", "#006E65", "#EEF5F6"


def label(x, y, text, size=14, color=ink, bold=False):
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.setFillColor(HexColor(color))
    c.drawString(x, y, text)


def card(x, y, title, lines):
    c.setFillColor(HexColor(light))
    c.roundRect(x, y, 242, 142, 10, stroke=0, fill=1)
    label(x+16, y+108, title, 17, sea, True)
    for i, line in enumerate(lines):
        label(x+16, y+78-i*21, line, 13)


def link(x, y, caption):
    c.setStrokeColor(HexColor(sea))
    c.setLineWidth(2)
    c.line(x, y, x+88, y)
    c.line(x+80, y+5, x+88, y)
    c.line(x+80, y-5, x+88, y)
    label(x+9, y+11, caption, 11, sea, True)


def sheet(num, slug, title, intro, rows, links, notes):
    global c
    c = Canvas(str(root / f"{num}-NID-{slug}.pdf"), pagesize=(1000, 580))
    c.setTitle("NID Registry | " + title)
    c.setAuthor("NID Registry contributors")
    c.setFillColor(HexColor(ink))
    c.rect(0, 446, 1000, 134, stroke=0, fill=1)
    label(45, 541, "NID REGISTRY    /    WINDOWS EDITION                                        SYSTEM DESIGN     /     "+num, 14, "#87E3D5", True)
    label(45, 482, title, 32, "#FFFFFF", True)
    label(45, 409, intro, 16)
    for i, (name, lines) in enumerate(rows):
        card(45+334*i, 230, name, lines)
        if num == "03" and i == 0:
            c.setStrokeColor(HexColor(sea))
            c.setLineWidth(2)
            c.lines([(166,372,166,389),(166,389,834,389),(834,389,834,372),(829,378,834,372),(839,378,834,372)])
            label(471, 392, "record_id", 11, sea, True)
        if i < 2 and links[i]:
            link(289+334*i, 297, links[i])
    for i, (key, value) in enumerate(notes):
        label(45, 181-i*42, key, 14, sea, True)
        label(224, 181-i*42, value)
    label(45, 34, "Training edition   /   Fictional records only", 12)
    label(680, 34, "Primary contributor   /   Arafat Rahman", 12)
    c.save()


sheet("01", "System-Architecture", "Local system architecture",
      "The browser and server run under the same Windows account. No cloud database is required.", [
    ("Browser", ["Directory and record forms", "Session and CSRF cookies", "Local stylesheets"]),
    ("Waitress + Django", ["Loopback interface only", "Authentication and permissions", "Record validation and encryption"]),
    ("SQLite", ["Encrypted personal fields", "Account and session tables", "Record activity history"])],
    ["HTTP", "ORM"], [
    ("Startup", "The launcher applies schema migrations and creates permission groups before opening the browser."),
    ("Exposure", "The local server binds to 127.0.0.1 on an available port. Do not forward this port to a network."),
    ("Data boundary", "Local keys share the Windows data directory with SQLite. Protect the Windows account.")])

sheet("02", "Record-Data-Flow", "Record update and conflict handling",
      "An editor submits a change against the revision displayed when the record was opened.", [
    ("01   Submit edit", ["Reference in the URL", "Name, birth date and address", "Revision and CSRF token"]),
    ("02   Check request", ["Verify session and permissions", "Check status and field values", "Seal the payload with Fernet"]),
    ("03   Commit changes", ["Match active row and revision", "Advance the revision number", "Append the update event"])],
    ["POST", "UPDATE"], [
    ("Access denied", "Missing permissions stop the operation before the record is changed."),
    ("Conflict  /  409", "A stale revision or archived record blocks the edit. Reopen the record to review the current values."),
    ("Atomic update", "If the event cannot be written, the transaction rolls back the record change as well.")])

sheet("03", "Database-Relationships", "SQLite entity relationships",
      "Each activity event belongs to one account and one record. A record may have many events.", [
    ("registry_event", ["PK   id", "FK   actor_id, record_id", "action, timestamp"]),
    ("auth_user", ["PK   id", "username, password hash", "is_active, is_staff, is_superuser"]),
    ("registry_record", ["PK   id   /   unique reference", "payload, revision", "active, updated"])],
    ["actor_id", ""], [
    ("User link", "Many events can point to one account through actor_id. Linked accounts are protected from deletion."),
    ("Record link", "Many events can point to one record through record_id. Archiving retains the activity history."),
    ("Payload", "The encrypted document includes the reference, full name, birth date and address.")])
