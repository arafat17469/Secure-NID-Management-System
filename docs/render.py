from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

root = Path(__file__).parent
c = Canvas(str(root / "NID-Registry-Technical-Guide.pdf"), pagesize=(900, 600))
c.setTitle("NID Registry | Windows operations and system design")
c.setAuthor("NID Registry contributors")
navy, teal, gray = "#112E44", "#086A63", "#42586A"


def text(x, y, s, size=13, color=navy, bold=False):
    c.setFillColor(HexColor(color))
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.drawString(x, y, s)


def arrow(x, y):
    c.setStrokeColor(HexColor(teal))
    c.setLineWidth(2)
    c.line(x, y, x+33, y)
    c.line(x+27, y+5, x+33, y)
    c.line(x+27, y-5, x+33, y)


def page(number, title, subtitle, cards, notes):
    c.setFillColor(HexColor("#F4F8FA"))
    c.rect(0, 0, 900, 600, fill=1, stroke=0)
    text(42, 550, "NID   /   REGISTRY      +      WINDOWS x64                                        TECHNICAL GUIDE     /     0" + str(number), 13, teal, True)
    text(42, 495, title, 31, navy, True)
    text(42, 464, subtitle, 15, gray)
    for i, (heading, lines) in enumerate(cards):
        x = 42 + 287*i
        c.setFillColor(HexColor(navy))
        c.roundRect(x, 265, 242, 157, 12, fill=1, stroke=0)
        text(x+18, 393, "0"+str(i+1), 12, "#7BE5C8", True)
        text(x+18, 360, heading, 18, "#FFFFFF", True)
        for k, line in enumerate(lines):
            text(x+18, 331-21*k, line, 13, "#D8E8F1")
        if i < 2:
            arrow(x+248, 345)
    for i, (label, note) in enumerate(notes):
        y = 212 - i*50
        text(42, y, label, 14, teal, True)
        text(200, y, note, 13, navy)
    text(42, 35, "Training software   /   Use fictional records only", 11, gray)
    text(625, 35, "Primary contributor   /   Arafat Rahman", 11, gray)
    c.showPage()


page(1, "Start your local registry", "The portable edition runs on one Windows PC. No separate Python or database install is required.", [
    ("Extract", ["Unzip the entire archive.", "Keep runtime and staticfiles", "beside Start Registry.cmd."]),
    ("Create an account", ["Open Start Registry.cmd.", "Press Enter. Set your username", "and a unique password."]),
    ("Open the directory", ["Use the browser tab that opens.", "Add a fictional record and copy", "its reference for future lookup."])], [
    ("Sign out", "Sign out in the browser, then press Ctrl+C in the terminal to stop the local server."),
    ("Storage", "The database and local keys live under %LOCALAPPDATA%\\NIDRegistry."),
    ("Access", "In Accounts, grant View Record first. Add Change Record only for editors.")])
page(2, "Request and storage architecture", "Each operation stays on the same computer. The desktop launcher binds to a loopback port.", [
    ("Browser", ["HTML forms and CSRF tokens", "Session cookie", "No third-party scripts"]),
    ("Waitress / Django", ["Login throttling and permissions", "Form validation and revision checks", "Fernet encryption of personal fields"]),
    ("SQLite", ["Encrypted record payloads", "Accounts and permission groups", "Record activity and session rows"])], [
    ("Read path", "The directory lists references only. Opening a record checks permission and logs the view."),
    ("Write path", "A matching revision permits a write. The edit and its audit event commit together."),
    ("Trust boundary", "Anyone controlling the Windows account can access local keys. Use a dedicated account.")])
page(3, "Database relationships", "One operator can generate many events. Each event refers to exactly one record.", [
    ("auth_user", ["id   /   primary key", "username, password hash", "groups and permissions"]),
    ("registry_event", ["actor_id   /   user reference", "record_id   /   record reference", "action, timestamp"]),
    ("registry_record", ["id   /   primary key", "reference   /   unique UUID", "payload, revision, active, updated"])], [
    ("Cardinality", "User  1 : N  Event     |     Event  N : 1  Record. Both references protect linked rows from deletion."),
    ("Encrypted fields", "Name, date of birth and address share an authenticated payload bound to the record UUID."),
    ("Visible metadata", "Status, timestamps, references and activity remain visible to the database owner.")])
page(4, "Backup and recovery", "Stop the running application before opening the launcher again for maintenance.", [
    ("Back up", ["Choose B in the launcher.", "Copy the .nid file off the PC.", "Store the recovery key separately."]),
    ("Restore", ["Keep the old data folder intact", "under a different name. Choose R.", "Enter the file path and key."]),
    ("Verify", ["Start the registry again.", "Sign in with the original account.", "Check a known record and event."])], [
    ("Integrity", "Restore verifies the archive, SQLite integrity and encrypted payloads before installing the files."),
    ("Sessions", "Existing sessions are cleared during restore. User accounts and permissions are preserved."),
    ("Recovery limits", "A lost recovery key cannot be reset. Keep a tested backup before updating the application.")])
c.save()
