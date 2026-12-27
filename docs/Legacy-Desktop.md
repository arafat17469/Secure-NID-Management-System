# Secure NID Management System

Maintained by [Arafat Rahman](https://github.com/arafat17469) ? [Contributing and tests](../CONTRIBUTING.md) ? [Changelog](../CHANGELOG.md)

A GTK 3 classroom demo for registering, searching and updating synthetic records in SQLite.

**Original author** [Md Naim](https://github.com/mdnaim2004)

> Use fictional data only. The legacy record format uses a fixed IV and lacks authenticated encryption. Historical commits contain a database and embedded credentials. Treat those credentials as public. Never import the bundled database.

## Windows C development in VS Code

Open the repository root with the Microsoft C/C++ extension. The Win32 configuration targets MSYS2 UCRT64 in C:/msys64. The Python and Node dependencies for Nexus do not provide GTK or the C standard headers.

From the MSYS2 UCRT64 shell install the build tools and development libraries.

~~~bash
pacman -S --needed mingw-w64-ucrt-x86_64-{gcc,gtk3,sqlite,openssl,qrencode,pkgconf}
~~~

In PowerShell run **.\run.bat --check** from the repository. This compiles the GTK application and the launcher, then runs the date checks without opening a database. Use **bash run.sh --check** on Linux. The package manager calls the QR package qrencode while pkg-config uses libqrencode.

If MSYS2 is installed elsewhere, set MSYS2_ROOT for run.bat and update the Win32 paths in .vscode/c_cpp_properties.json. Use **C/C++: Log Diagnostics** to verify the selected compiler and include directories. Reload the VS Code window if the extension was running before GCC was installed.

## Start a fresh demo

On Ubuntu install the build dependencies and start from the repository root.

~~~bash
sudo apt install build-essential pkg-config libgtk-3-dev libsqlite3-dev libssl-dev libqrencode-dev
read -rsp "Persistent random data key (32+ bytes): " NID_DATA_KEY; echo
read -rsp "Initial admin password (12+ bytes): " NID_ADMIN_PASSWORD; echo
export NID_DATA_KEY NID_ADMIN_PASSWORD
bash run.sh
unset NID_ADMIN_PASSWORD
~~~

Sign in as **mdnaim** with the password you chose. Keep the same randomly generated data key in a password manager for every launch. The first launch binds the new nid_demo.db to that key. Later launches only need NID_DATA_KEY. Existing national_id.db files are left untouched. On Windows use MSYS2 MinGW with equivalent packages and Bash.

## Record management

Register fictional citizens, look up an ID, edit or deactivate records, and inspect the audit log. Dates must be real calendar dates in DD-MM-YYYY. Both forms preserve the original 1900?2007 course constraint.

## License scope

[MIT](../LICENSE-MIT) applies only to the new standalone date validator and its tests. The original author described the application as educational and academic. This edition grants no additional rights to the original application, diagrams, or slides.

## Level 0 DFD

```
                    ┌────────────────────────────────┐
                    │                                │
                    │         ADMIN USER             │
                    │        (mdnaim/etc.)           │
                    │                                │
                    └───────┬────────────────▲───────┘
                            │                │
              Login Info    │                │  Login Result
              Citizen Data  │                │  Citizen Info
              NID Request   │                │  QR Code
              CRUD Command  │                │  Audit Logs
                            │                │  Error/Success
                            ▼                │
                ┌───────────────────────────────────┐
                │                                   │
                │            P0                     │
                │   NATIONAL ID MANAGEMENT          │
                │          SYSTEM                   │
                │                                   │
                └───┬──────────┬──────────┬─────────┘
                    │          │          │
          Read/Write│  Read/   │   Write  │
          Citizen   │  Verify  │   Log    │
                    ▼          ▼          ▼
            ┌───────────┐ ┌─────────┐ ┌────────────┐
            │    D1     │ │   D2    │ │    D3      │
            │ CITIZENS  │ │  USERS  │ │ AUDIT_LOGS │
            │    DB     │ │   DB    │ │    DB      │
            └───────────┘ └─────────┘ └────────────┘

                            │
                            │ QR Code Output
                            ▼
                ┌───────────────────────────────┐
                │   MOBILE / VERIFIER           │
                │   (QR Scanner)                │
                └───────────────────────────────┘
```

---

## Level 1 DFD

```text
┌─────────────────┐                                       ┌──────────────────┐
│   ADMIN USER    │                                       │ MOBILE/VERIFIER  │
└────────┬────────┘                                       └────────▲─────────┘
         │                                                         │
         │ username,                                            QR Code
         │ password                                              Image
         ▼                                                         │
┌─────────────────────┐    query user       ┌──────────────────┐   │
│        P1           │────────────────────▶│       D2         │   │
│  USER               │◀────────────────────│     USERS DB     │   │
│  AUTHENTICATION     │  hash, salt         └──────────────────┘   │
└────────┬────────────┘                                            │
         │ login success/fail                                      │
         ▼                                                         │
┌─────────────────────────────────────────────────────────────┐    │
│              ADMIN DASHBOARD (Session)                     │     │
└──┬──────────┬──────────┬──────────┬──────────┬─────────────┘     │
   │          │          │          │          │                   │
   │ Register │ Update   │ Delete   │ Search   │ QR Request        │
   │ Data     │ Data     │ NID      │ NID      │ (NID)             │
   ▼          ▼          ▼          ▼          ▼                   │
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────────────┐     │
│   P2   │ │   P2   │ │   P3   │ │   P4   │ │      P5        │─────┘
│REGISTER│ │ UPDATE │ │ DELETE │ │ SEARCH │ │ QR GENERATION  │
│CITIZEN │ │CITIZEN │ │CITIZEN │ │CITIZEN │ │ & VERIFICATION │
└───┬────┘ └───┬────┘ └───┬────┘ └───┬────┘ └───────┬────────┘
    │INSERT    │UPDATE    │DELETE    │SELECT        │SELECT
    ▼          ▼          ▼          ▼              ▼
┌────────────────────────────────────────────────────────────┐
│                           D1                               │
│                     CITIZENS DB                            │
│ (nid, name, dob, gender, address, father_name,             │
│  mother_name, blood_group, is_active,                      │
│  created_at, last_modified)                                │
└────────────────────────────────────────────────────────────┘
         ▲            ▲           ▲          ▲        ▲
         │            │           │          │        │
         │ citizen    │ updated   │ success  │ citizen│ citizen
         │ saved      │ record    │ deleted  │ record │ record
         │            │           │          │        │
         ▼            ▼           ▼          ▼        ▼
┌────────────────────────────────────────────────────────────┐
│                           ADMIN                            │
│      (Success/Error Messages, Citizen Details)             │
└────────────────────────────────────────────────────────────┘

   Each CRUD/QR process also sends log info ──────┐
                                                  ▼
                                       ┌──────────────────┐
                                       │       P6         │
                                       │ AUDIT LOGGING    │
                                       │ (log_activity)   │
                                       └────────┬─────────┘
                                                │ INSERT
                                                ▼
                                       ┌──────────────────┐
                                       │       D3         │
                                       │  AUDIT_LOGS DB   │
                                       │ (id, nid,        │
                                       │  timestamp,      │
                                       │  activity_type)  │
                                       └──────────────────┘
                                                │
                                                │ View Logs
                                                ▼
                                       ┌──────────────────┐
                                       │       P7         │
                                       │  VIEW AUDIT      │
                                       │     LOGS         │
                                       └────────┬─────────┘
                                                │
                                                ▼
                                             ADMIN
```

---
---

## Database Tables

### citizens

Stores citizen information:

- NID
- Name
- DOB
- Gender
- Address
- Parents Information
- Blood Group
- Status

### users

Stores admin password hashes and account metadata.

### audit_logs

Stores system activity history.

---
