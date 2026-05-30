```
███████╗███████╗ ██████╗██╗   ██╗██████╗ ███████╗    ███╗   ██╗██╗██████╗ 
██╔════╝██╔════╝██╔════╝██║   ██║██╔══██╗██╔════╝    ████╗  ██║██║██╔══██╗
███████╗█████╗  ██║     ██║   ██║██████╔╝█████╗      ██╔██╗ ██║██║██║  ██║
╚════██║██╔══╝  ██║     ██║   ██║██╔══██╗██╔══╝      ██║╚██╗██║██║██║  ██║
███████║███████╗╚██████╗╚██████╔╝██║  ██║███████╗    ██║ ╚████║██║██████╔╝
╚══════╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝    ╚═╝  ╚═══╝╚═╝╚═════╝ 

███╗   ███╗ █████╗ ███╗   ██╗ █████╗  ██████╗ ███████╗███╗   ███╗███████╗███╗   ██╗████████╗
████╗ ████║██╔══██╗████╗  ██║██╔══██╗██╔════╝ ██╔════╝████╗ ████║██╔════╝████╗  ██║╚══██╔══╝
██╔████╔██║███████║██╔██╗ ██║███████║██║  ███╗█████╗  ██╔████╔██║█████╗  ██╔██╗ ██║   ██║   
██║╚██╔╝██║██╔══██║██║╚██╗██║██╔══██║██║   ██║██╔══╝  ██║╚██╔╝██║██╔══╝  ██║╚██╗██║   ██║   
██║ ╚═╝ ██║██║  ██║██║ ╚████║██║  ██║╚██████╔╝███████╗██║ ╚═╝ ██║███████╗██║ ╚████║   ██║   
╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝     ╚═╝╚══════╝╚═╝  ╚═══╝   ╚═╝
```

A desktop **National ID (NID) Management System** built with **C**, **GTK+3**, **SQLite**, **OpenSSL**, and **libqrencode**.

The application provides a GUI-based workflow for secure admin login, citizen record management, audit logging, and QR code generation.

---

## Features

### Core Features

- Secure admin login
- Citizen registration
- View all registered citizens
- Search citizen records by NID
- Update citizen information
- Delete citizen records
- Audit log tracking
- SQLite database integration
- Graphical user interface using GTK+3

---

## Advanced Features

### Security System

- Password hashing using OpenSSL
- PBKDF2 + SHA256 key derivation
- Random salt generation
- Secure authentication system

### QR Verification System

- Generate QR codes for citizen records
- QR-based verification data output

### NID Application Guide

- NID application guide window
- Required documents information
- Eligibility guidelines
- Citizen support information

---

## Technologies Used

| Technology | Purpose |
|---|---|
| C Programming | Core Development |
| GTK+3 | GUI Development |
| SQLite3 | Database Management |
| OpenSSL | Security & Encryption |
| libqrencode | QR Code Generation |

---

## System Modules

### 1. Authentication Module

Provides secure admin login functionality using encrypted password verification.

### 2. Citizen Management Module

Handles:

- Registration
- Searching
- Updating
- Deleting
- Viewing citizen records

### 3. Database Module

Stores all citizen information securely using SQLite database.

### 4. Audit Log Module

Tracks important activities such as:

- Registration
- Search
- Update
- Delete
- QR generation

### 5. QR Module

Generates QR codes containing citizen verification data.

---
---

# Data Flow Diagram (DFD)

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

Stores admin login information securely.

### audit_logs

Stores system activity history.

---

## Installation Requirements

Before running the project, install the following dependencies:

### Ubuntu / Linux Mint

```bash
sudo apt update

sudo apt install gcc gtk+-3.0 libgtk-3-dev sqlite3 libsqlite3-dev libssl-dev libqrencode-dev pkg-config
```

---

## Compile Command

```bash
gcc nid_system.c -o nid_system $(pkg-config --cflags --libs gtk+-3.0) -lsqlite3 -lssl -lcrypto -lqrencode
```

---

## Run the Project

### Option 1: Using Launcher Script (Recommended)

```bash
./run.sh
```

The launcher script automatically handles environment setup.

### Option 2: Manual Execution

```bash
env -u GTK_PATH -u GTK_EXE_PREFIX -u GTK_MODULES -u GTK_IM_MODULE_FILE ./nid_system
```

**Note:** The first method is simpler and recommended for regular use.

---

## Default Admin Credentials

```text
Username: mdnaim
Password: mdnaim2004@
```

---

## GUI Preview

The system includes:

- Professional login interface
- Admin dashboard
- Citizen management forms
- Search window
- QR generation window
- Audit log viewer

---

## Security Highlights

- Secure Password Storage
- Salted Hash Authentication
- Database Protection
- Audit Logging
- Verification System

---

## Future Improvements

- Face recognition integration
- Fingerprint authentication
- Cloud database support
- Multi-admin system
- Online verification API
- Smart card integration

---

## Project Objectives

The goal of this project is to develop a secure and user-friendly digital identity management system that demonstrates:

- Secure data handling
- Database integration
- GUI application development
- Encryption techniques
- Real-world government system simulation

---

## Author

**Md Naim**  
CSE Undergraduate Student  
Bangladesh

GitHub: `mdnaim2004`

---

## License

This project is developed for educational and academic purposes.

---

## Project Status

Completed with:

- Secure authentication
- Full CRUD operations
- QR generation
- GTK GUI
- Database integration
- Security features

---

## Cross-platform build & run

This project is primarily developed and tested on Linux. To help run it on other platforms (macOS, Windows), use the provided helpers:

- Unix-like (Linux / macOS):

```bash
./run.sh        # launcher: will try to build then run (prefers C helper if present)
gcc build_and_run.c -o build_and_run   # compile the C-only helper
./build_and_run                       # build_and_run will compile nid_system and run it
```

- Windows (MSYS2 / MinGW):

```bat
run.bat         # attempts to build with gcc and run nid_system.exe
gcc build_and_run.c -o build_and_run.exe
build_and_run.exe
```

Notes:

- On macOS you may need to install GTK3 via Homebrew (`brew install gtk+3 pkg-config openssl sqlite qrencode`) and ensure `pkg-config` is on your `PATH`.
- On Windows we recommend MSYS2: install `mingw-w64-x86_64-toolchain`, `mingw-w64-x86_64-gtk3`, `mingw-w64-x86_64-openssl`, `mingw-w64-x86_64-sqlite3`, `mingw-w64-x86_64-libqrencode` and run from the MinGW shell.
- If build fails, review the dependency section earlier in this README for package names and installation commands.
