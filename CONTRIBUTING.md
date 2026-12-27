# Contributing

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
