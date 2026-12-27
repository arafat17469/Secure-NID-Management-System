# NID Nexus | Digital Identity Management Platform

**Independent demo for synthetic data only. This is not a government NID system.**

[Web setup and deployment](docs/Nexus.md) | [Next.js dashboard](web/app) | [Django services](nexus)

Run **Start Nexus.cmd** from this source checkout with Python 3.12 and Node 24 for the bilingual dashboard, authenticator login, correction approvals, signed training cards and activity reports. Docker Compose pairs the web application with PostgreSQL. The Windows ZIP below is the separate classic edition.

## NID Registry for Windows

A local training application for managing fictional identity records. The browser is the interface. A Django server runs on the same Windows PC and stores records in SQLite.

[Download Windows x64](https://github.com/arafat17469/Secure-NID-Management-System/raw/refs/heads/main/downloads/NID-Registry.zip) ? [Technical guide](docs/NID-Registry-Technical-Guide.pdf) ? [Release notes](CHANGELOG.md)

## Architecture diagrams (PDF)

1. [Windows system architecture](docs/01-NID-System-Architecture.pdf)
2. [Record data flow and conflict handling](docs/02-NID-Record-Data-Flow.pdf)
3. [SQLite database relationships](docs/03-NID-Database-Relationships.pdf)

The [original desktop diagrams](docs/legacy) are archived separately.

## First run

1. Extract the entire ZIP to a writable folder. Open **Start Registry.cmd**.
2. Press Enter. Create an administrator username and a unique password. Email is optional. Password characters stay hidden while you type.
3. Sign in at the loopback address printed in the terminal. Keep that window open while using the registry.
4. Choose **New record**, enter fictional details and save. Copy the reference from the detail page to find the record later.
5. Sign out and press Ctrl+C in the terminal when finished.

No separate Python, database server or cloud account is required. The package is unsigned. Verify the SHA-256 checksum against downloads/SHA256SUMS.txt before use.

## Access and records

Under **Accounts**, create a user, reopen the account and assign one group. Leave staff and superuser access disabled for ordinary operators.

| Group | Directory and details | Create, edit, archive and restore | Activity |
| --- | --- | --- | --- |
| Registry readers | Yes | No | No |
| Registry editors | Yes | Yes | No |
| Registry auditors | Yes | No | Yes |

The directory supports exact UUID lookup, status filters and paging. Changes require the current revision. If an edit conflicts, reopen the record before saving again. Archiving preserves history. The detail view shows the latest 20 events to authorized users.

## Backup and restore

The Windows launcher stores data under **%LOCALAPPDATA%\\NIDRegistry**. Stop the server before maintenance. Reopen the launcher and choose **B**. Copy the encrypted .nid snapshot to separate storage and save the one-time displayed recovery key separately.

For recovery, keep the original data folder under a different name. Start the launcher, choose **R**, enter the backup path and recovery key, then restart. Existing data is never overwritten. Check a known reference and its activity after recovery. Losing both the keys and access to the original installation makes recovery impossible.

## Security boundaries

Use synthetic records only. This is an educational project, independent of government systems. Personal fields are encrypted with Fernet. References, timestamps, account metadata and event history remain visible in SQLite. Local keys are stored beside the database. Anyone controlling the Windows account can access both. The activity log is not tamper-proof.

The server listens on 127.0.0.1 over local HTTP. Do not expose it to a network. Sessions expire after 15 minutes of inactivity. Five failed logins for the same username and IP trigger a 15-minute cooldown.

## Project files

- [Development and checks](CONTRIBUTING.md)
- [Classic GTK application](docs/Legacy-Desktop.md) and [original diagrams](docs/legacy)
- [MIT scope](LICENSE-MIT) for the new registry code and standalone date checks. Bundled dependencies retain their own licenses.

The web edition starts with a separate database. It does not import the legacy database or implement the classic QR workflow. Old repository history contains embedded credentials and a database. Never reuse them.

## Contributors

- **Md Naim** ? original desktop application and cross-platform build support
- **Md. Meahadi Hasan** ? desktop code and documentation
- **MD Sohanur Rahman** ? desktop code
- **[Arafat Rahman](https://github.com/arafat17469)** ? primary contributor and maintainer, Windows edition and full-stack registry
