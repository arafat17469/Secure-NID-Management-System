# Windows registry development

Use Python 3.12 in a clean virtual environment. From the repository root run the following once.

~~~powershell
python -m pip install -r requirements.txt
python init_demo.py
python manage.py collectstatic --noinput
python manage.py test
python desktop.py
~~~

The launcher migrates the Windows data directory automatically. Management commands use the separate project directory unless NID_STORAGE is set. Never commit keys or test databases.

## Packaging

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

## Verify locally

Install the Ubuntu packages in the README. Use synthetic records. Try 29-02-2000 and 29-02-1900 on both forms. Restart with the same key and verify the saved record.

~~~sh
cc -std=c11 -Wall -Wextra -Werror test_dob.c -o test_dob
./test_dob
cc nid_system.c -o nid_system $(pkg-config --cflags --libs gtk+-3.0 sqlite3 openssl libqrencode)
~~~

## Review and release

Include the commands you ran and any skipped checks in your pull request. Add screenshots for interface changes with synthetic inputs. Keep secrets, local databases and compiled files out of commits. Report sensitive findings privately to the maintainer.

Before tagging a release, check CI on the exact commit, repeat the example above, and move the Unreleased notes to a dated version in CHANGELOG.md. Document compatibility changes and rollback steps.
