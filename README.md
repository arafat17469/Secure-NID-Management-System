![NID Nexus | Digital Identity Management](docs/images/nexus-cover.png)

# NID Nexus

Maintained by **[Arafat Rahman](https://github.com/arafat17469)** · [Contributors](#contributors) · [Contributing](CONTRIBUTING.md) · [License scope](LICENSE)

What happens when two people correct the same record? A useful registry should show who requested each change, let someone else review it, and prevent an old form from overwriting newer work. NID Nexus lets you follow that process from the first edit to the audit history.

This project grew from a C and GTK classroom application. I maintain the web and Windows editions alongside that original work so contributors can explore the same problem on a desktop, in a browser, or with a PostgreSQL server.

> **Use fictional records only.** This is an independent educational project with no government affiliation. It cannot issue national IDs or verify a person's legal identity. Never enter real NID numbers, documents, photos, or personal details.

[Try Nexus](#run-nexus-on-windows) · [Download the portable registry](#portable-windows-registry) · [Read the deployment guide](docs/Nexus.md) · [Report a bug](https://github.com/arafat17469/Secure-NID-Management-System/issues/new/choose)

## Choose an edition

| Edition | Best starting point | Storage | How to start |
| --- | --- | --- | --- |
| **NID Nexus** | Two-person reviews, signed sample cards, reports and bilingual dashboards | SQLite locally, PostgreSQL with Compose | [Start Nexus.cmd](Start%20Nexus.cmd) from a source checkout |
| **Windows Registry** | A single-PC demonstration without a separate Python installation | Local SQLite | [Windows x64 ZIP](https://github.com/arafat17469/Secure-NID-Management-System/raw/refs/heads/main/downloads/NID-Registry.zip) |
| **Classic GTK** | C development, native forms and the original classroom design | Separate SQLite demo database | [Desktop build guide](docs/Legacy-Desktop.md) |

The editions have separate databases. Installing one does not migrate records from another. Choose Nexus if you want the approval queue or authenticator sign-in.

## Run Nexus on Windows

Install Git, Python 3.12 and Node.js 24 with npm. Open PowerShell in the directory where you keep projects.

~~~powershell
git clone https://github.com/arafat17469/Secure-NID-Management-System.git
Set-Location Secure-NID-Management-System
.\Start Nexus.cmd
~~~

Already have a checkout? Run the last command from the repository root.

1. Allow the launcher to install dependencies, build the dashboard and apply migrations. The first setup needs internet access.
2. Create your administrator account. Enter the displayed setup key into an authenticator app in a private setting. Store the key securely.
3. Visit [the local dashboard](http://127.0.0.1:8031/) and sign in with your password and six-digit code.
4. Keep the terminal open while you work. Sign out and press Ctrl+C to stop the server.

For a server installation, follow the [Docker Compose and PostgreSQL guide](docs/Nexus.md). Keep the local Windows launcher on loopback.

## Walk through a correction

This is the first scenario I recommend trying. It makes the difference between saving a form and approving a change easy to see.

1. **Set up two accounts.** In Accounts, create two ordinary users and assign one to **Nexus Maker** and the other to **Nexus Checker**. Leave staff and superuser access disabled. Follow the [authenticator enrollment steps](docs/Nexus.md) for each account.
2. **Create a fictional record.** As the maker, enter `Demo Person`, `2000-02-29` and `12 Example Lane`. Copy the record reference.
3. **Propose a correction.** Change the address to `21 Example Lane` and save. The request should appear in **Requests**. The stored address should still read `12 Example Lane`.
4. **Review independently.** Sign in as the checker, compare the proposal with the current record and approve it. Reopen the reference to see the new address and revision.
5. **Check the history.** An auditor can inspect the events. Try rejecting a second proposal and confirm that the approved address stays unchanged.

A maker cannot approve their own proposal. If the record changes before review, an outdated approval fails. Reopen the record before submitting a replacement. Creation, archiving and restoration take effect immediately.

### Nexus permissions

| Group | Read records | Create and propose edits | Archive and restore | Review corrections | Activity and exports |
| --- | --- | --- | --- | --- | --- |
| Reader | Yes | — | — | — | — |
| Maker | Yes | Yes | Yes | — | — |
| Checker | Yes | — | — | Yes | — |
| Auditor | Yes | — | — | — | Yes |

Permissions accumulate when an account belongs to multiple groups. Use separate accounts for the walkthrough.

## What the dashboard shows

- **Directory.** Search by at least four leading characters of a record reference. Combine status and time filters to narrow the list. Names and addresses are not search keys.
- **Activity.** Inspect seven days of non-view events, including card previews and verification. The visible dashboard checks for updates every 15 seconds.
- **Reports.** Auditors can export up to 1,000 matching records as PDF or Excel. Exports contain the reference, status, revision and UTC update time. Names, birth dates and addresses stay out of the report.
- **Language and display.** Switch the dashboard between Bangla and English or choose a light or dark theme. The account and editing forms use English.

### Two ways to check a sample card

The online QR opens an authenticated page that checks the active record and its revision. The offline QR contains an ECDSA-signed receipt valid for five minutes. A verifier needs a trusted copy of the public key. Offline verification cannot detect a later archive or edit.

See the [verification instructions](docs/Nexus.md) and [offline verifier](nexus/offline.py).

## How the pieces fit together

![Nexus deployment with a Next.js dashboard, Django REST API and PostgreSQL](docs/images/web-architecture.png)

The browser loads a static Next.js dashboard served by Django. The dashboard requests data from the [overview API](nexus/api.py). Django also renders the record forms and handles sign-in, permissions and approvals. In the Compose deployment, PostgreSQL stores records, requests and events.

| Where to look | What you will find |
| --- | --- |
| [web/app](web/app) | Next.js, TypeScript, filters, charts and translations |
| [nexus](nexus) | REST overview, TOTP, correction queue, reports, QR receipts and audit checks |
| [registry](registry) | Shared Django models, forms, record views and tests |
| [portal](portal) | Base Django configuration and desktop routes |
| [desktop.py](desktop.py) | Windows launcher, snapshots and recovery |
| [compose.yaml](compose.yaml) | Caddy, application server, PostgreSQL and daily database dumps |

## Portable Windows Registry

Download the [Windows x64 ZIP](https://github.com/arafat17469/Secure-NID-Management-System/raw/refs/heads/main/downloads/NID-Registry.zip) and compare its SHA-256 digest with [the published checksum](downloads/SHA256SUMS.txt). The package is unsigned.

~~~powershell
Get-FileHash .\NID-Registry.zip -Algorithm SHA256
~~~

Extract the entire archive, open **Start Registry.cmd** and press Enter. Create the first administrator and use the local address printed in the terminal. This edition includes its own Python runtime. Its groups are Registry readers, Registry editors and Registry auditors.

**Recovery.** Stop the server and reopen the launcher. Choose **B** for an encrypted snapshot. Keep the recovery key separately from the `.nid` file. To restore, preserve the existing `%LOCALAPPDATA%\NIDRegistry` directory under a different name, choose **R**, provide the backup and key, and restart. Check a known fictional record and its history.

### Windows technical drawings

[Setup and recovery guide](docs/NID-Registry-Technical-Guide.pdf) · [System architecture](docs/01-NID-System-Architecture.pdf) · [Record data flow](docs/02-NID-Record-Data-Flow.pdf) · [Database relationships](docs/03-NID-Database-Relationships.pdf) · [Original GTK diagrams](docs/legacy)

## Data handling and limits

Personal fields share an encrypted record payload. References, timestamps, account metadata and activity remain visible to the database owner. The portable edition keeps keys beside its database. Anyone controlling that Windows account can access both.

Nexus links registry events with keyed digests. Run `python manage.py checkaudit` in the Nexus environment and keep trusted checkpoints outside the database. Detecting removal of the latest events requires an earlier checkpoint. The classic Windows activity history does not use this chain.

The Compose backup job writes local PostgreSQL dumps without separate encryption. Plan protected off-host storage and test restores. Historical repository revisions contain a legacy database and embedded credentials. Never reuse those files or credentials.

## Open-source contributions

A useful first contribution can be as small as a repeatable bug report. Tell us which edition you ran, what you expected and what happened. Use invented values throughout.

- **Frontend:** Check a narrow mobile layout in both languages and describe any clipped controls.
- **Backend:** Add a regression test for a stale correction or a permission boundary.
- **Documentation:** Try setup on a clean machine and identify the first step that needs clarification.

Read [CONTRIBUTING.md](CONTRIBUTING.md) for setup, checks and pull requests. For sensitive findings, follow [SECURITY.md](SECURITY.md). See the [changelog](CHANGELOG.md) for development notes.

## Contributors

| Contributor | Work |
| --- | --- |
| **[Arafat Rahman](https://github.com/arafat17469)** | **Primary contributor and maintainer.** Nexus web platform, Windows registry, integration, testing and documentation |
| Md Naim | Original desktop application and cross-platform build support |
| Md. Meahadi Hasan | C application changes and documentation |
| MD Sohanur Rahman | C application changes |

The [commit history](https://github.com/arafat17469/Secure-NID-Management-System/commits/main/) records individual contributions.

## License

The Nexus and Windows registry components listed in [LICENSE-MIT](LICENSE-MIT) are open source under the MIT License. The repository also contains legacy work and third-party components with separate terms. Review [LICENSE](LICENSE) before copying or redistributing files.
