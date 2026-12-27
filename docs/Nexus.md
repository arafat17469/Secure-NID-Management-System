# NID Nexus · Digital Identity Management Platform

Independent training demo. No government affiliation. Enter fictional data only.

## Local setup

The portable Windows ZIP runs the original local registry. The web dashboard, TOTP and review queue are in the source checkout. On Windows install Python 3.12 and Node 24 with npm. Run **Start Nexus.cmd** from the source folder. First setup downloads dependencies. Create an administrator, put the displayed setup key into your authenticator in private and securely back up that key. Visit http://127.0.0.1:8031. This local edition uses a separate SQLite database.

## Review a correction

1. Under Accounts create two non-staff users. Assign Nexus Maker and Nexus Checker separately. Reader and Auditor groups are also available.
2. In a private terminal run the enrollment command below once per user. Do not share terminal logs.
3. As Maker create a fictional record. Edit the address. The original remains unchanged until approval.
4. As Checker open Requests, compare proposed fields with the linked record and approve or reject. Self-approval and stale approvals are blocked. Creation and archive actions take effect immediately.
5. As Auditor download PDF or Excel reports. They contain only reference, status, revision and timestamp. Limit each export to 1,000 records using filters.

~~~powershell
$env:NEXUS_LOCAL="1"
$env:DJANGO_SETTINGS_MODULE="nexus.settings"
.venv-nexus\Scripts\python manage.py enroll USERNAME
~~~

The dashboard supports Bangla and English. Other forms are English. Activity refreshes every 15 seconds when visible. The chart counts non-view events including previews and verification. Search accepts at least four leading reference characters. Names and addresses are not indexed.

## Verify a sample card

The first QR checks current status and revision after staff login. For the second, transfer nexus-public.pem to a verifier over a trusted channel. Run **python nexus/offline.py nexus-public.pem** and paste the scanned token. This verifies a five-minute ECDSA receipt. It cannot check revocation or prove identity.

## Private cloud demo

Use Linux with Docker Compose, DNS and ports 80 and 443. Expose only Caddy. Install requirements-web.txt and run **python nexus/keygen.py** once on the host. Grant the app container read access to the signing key. Keep these variables in a protected, untracked .env file.

| Variable | Value |
| --- | --- |
| NEXUS_HOST | Exact hostname without scheme |
| NEXUS_SECRET | Independent secrets.token_urlsafe(64) |
| NEXUS_DATA_KEY | Independent Fernet.generate_key().decode() |
| PGPASSWORD | Independent secrets.token_hex(32) |

~~~sh
docker compose config --quiet
docker compose up -d --build
docker compose logs app
# Wait for migrations and Gunicorn startup
docker compose exec app python manage.py bootstrap
docker compose exec app python manage.py enroll USERNAME
docker compose exec app python manage.py check --deploy
docker compose exec app python manage.py checkaudit
~~~

Check the audit chain during a quiet window and retain regular checkpoints outside the database. Detecting removal of the latest entries requires a prior external checkpoint. Registry events are covered, not every admin action or HTTP request.

The snapshots service runs pg_dump at startup and every 24 hours. It checks the archive listing. Dumps stay on a local volume without additional encryption. Arrange encrypted off-host copies, retention, disk alerts and restore drills. Store keys separately. Test pg_restore in an isolated database with matching keys, clear restored sessions and verify the audit chain before use.

## Development

Run npm ci, npm run build and npm test inside web. Install requirements-web.txt. Run python init_demo.py and python nexus/keygen.py once in a fresh checkout. With the local variables above, run python manage.py collectstatic --noinput and python manage.py test nexus.checks_web. NEXUS_TEST_DB can point at a disposable PostgreSQL instance with test database creation rights. Desktop tests use portal.settings and python manage.py test registry.
