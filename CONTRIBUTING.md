# Contributing to NID Nexus

Thanks for taking the time to try the project. A clear reproduction, a translation correction or a small test is a good first contribution.

## Start with one change

1. Read the [license scope](LICENSE) and identify the edition you want to change. The original classroom materials have separate terms.
2. Check [open issues](https://github.com/arafat17469/Secure-NID-Management-System/issues) for related work. Discuss major schema or permission changes before writing a large patch.
3. Fork the repository, clone your fork and create a branch with `git switch -c fix/short-description`.
4. Use fictional records. Add a regression test when fixing behavior. Run the checks for the edition you changed.
5. Review `git diff --check` and `git status`. Push your branch and open a pull request against `main`. Include the steps a reviewer can repeat.

Never attach real records, local databases, authenticator codes or keys. Follow [SECURITY.md](SECURITY.md) for sensitive reports.

## Nexus web checks

Use Python 3.12 and Node 24. From the repository root in PowerShell, start with a fresh checkout. The key creation steps are for first setup only. Never replace keys belonging to an existing database.

~~~powershell
python -m venv .venv-nexus
$py = ".\.venv-nexus\Scripts\python.exe"
& $py -m pip install -r requirements-web.txt
if (!(Test-Path .demo-keys.json)) { & $py init_demo.py }
if (!(Test-Path nexus-private.pem)) { & $py nexus/keygen.py }
npm.cmd --prefix web ci
npm.cmd --prefix web run build
npm.cmd --prefix web test
$env:NEXUS_LOCAL = "1"
$env:DJANGO_SETTINGS_MODULE = "nexus.settings"
& $py manage.py collectstatic --noinput
& $py manage.py makemigrations --check --dry-run
& $py manage.py test nexus.checks_web
~~~

Use a separate terminal for desktop checks so the Nexus environment does not carry over. See [Nexus setup](docs/Nexus.md) for PostgreSQL testing and authenticator enrollment.

## Windows registry development

Use Python 3.12 in a clean virtual environment. From the repository root run the following once.

~~~powershell
python -m pip install -r requirements.txt
python init_demo.py
python manage.py collectstatic --noinput
python manage.py test
python desktop.py
~~~

The launcher migrates the Windows data directory automatically. Management commands use the separate project directory unless NID_STORAGE is set. Never commit keys or test databases.

### Packaging

Extract the signed CPython 3.12 x64 embeddable distribution into a new sibling NID-Registry/runtime folder. Verify python.exe with Get-AuthenticodeSignature. From the project root run the following after collecting static files.

~~~powershell
python -m pip install --no-compile --target ../NID-Registry/runtime/packages -r requirements.txt
python build_windows.py ../NID-Registry
../NID-Registry/runtime/python.exe smoke_windows.py
Get-FileHash ../NID-Registry.zip -Algorithm SHA256
~~~

Use an empty build folder for each distribution. Check the extracted archive with the smoke test before updating downloads. Regenerate the guide with ReportLab and python docs/render.py.

## Legacy C application

Start from a clean branch. Describe the observed behavior, expected result and a minimal example. Include one regression test for each fix.

### Verify locally

See [the desktop guide](docs/Legacy-Desktop.md) for dependencies. On Windows run `run.bat --check`. Use synthetic records. Try 29-02-2000 and 29-02-1900 on both forms. Restart with the same key and verify the saved record.

~~~sh
cc -std=c11 -Wall -Wextra -Werror test_dob.c -o test_dob
./test_dob
cc nid_system.c -o nid_system $(pkg-config --cflags --libs gtk+-3.0 sqlite3 openssl libqrencode)
~~~

## Review and release

Include the commands you ran and any skipped checks in your pull request. Add screenshots for interface changes with synthetic inputs. Keep secrets, local databases and compiled files out of commits. Report sensitive findings privately to the maintainer.

Before tagging a release, check CI on the exact commit, repeat the example above, and move the Unreleased notes to a dated version in CHANGELOG.md. Document compatibility changes and rollback steps.
