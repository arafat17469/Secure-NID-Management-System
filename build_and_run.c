/*
 * build_and_run.c
 *
 * Cross-platform C helper to build and run nid_system.c using only C.
 * - On Unix-like systems it tries to use `pkg-config` for GTK flags.
 * - On Windows (MSYS2/MinGW) it falls back to linking against common libs.
 *
 * Compile:
 *   gcc build_and_run.c -o build_and_run
 *
 * Then run:
 *   ./build_and_run
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int run_cmd(const char *cmd)
{
    int rc = system(cmd);
    if (rc == -1)
        return -1;
    return WEXITSTATUS(rc);
}

static void strip_newline(char *s)
{
    char *p = strchr(s, '\n');
    if (p)
        *p = '\0';
}

int main(int argc, char **argv)
{
    (void)argc;
    (void)argv;
    printf("build_and_run: C helper starting...\n");

#ifdef _WIN32
    /* Windows build path (MSYS2/MinGW recommended) */
    const char *build_cmd = "gcc nid_system.c -o nid_system.exe -lgtk-3 -lsqlite3 -lssl -lcrypto -lqrencode";
    printf("Building (Windows): %s\n", build_cmd);
    if (system(build_cmd) != 0)
    {
        fprintf(stderr, "Build failed. Ensure MSYS2/MinGW and required packages are installed.\n");
        return 1;
    }
    printf("Running nid_system.exe\n");
    return system("nid_system.exe");
#else
    /* Unix-like systems */
    char pkg_out[1024] = {0};
    FILE *fp = popen("pkg-config --cflags --libs gtk+-3.0 2>/dev/null", "r");
    if (fp)
    {
        char tmp[256];
        while (fgets(tmp, sizeof(tmp), fp))
        {
            if (strlen(pkg_out) + strlen(tmp) + 2 < sizeof(pkg_out))
            {
                strcat(pkg_out, tmp);
            }
        }
        pclose(fp);
        strip_newline(pkg_out);
    }

    char build_cmd[2048];
    if (strlen(pkg_out) > 0)
    {
        snprintf(build_cmd, sizeof(build_cmd), "gcc nid_system.c -o nid_system %s -lsqlite3 -lssl -lcrypto -lqrencode", pkg_out);
    }
    else
    {
        /* Fallback if pkg-config not available */
        snprintf(build_cmd, sizeof(build_cmd), "gcc nid_system.c -o nid_system -lgtk-3 -lsqlite3 -lssl -lcrypto -lqrencode");
    }

    printf("Building (Unix): %s\n", build_cmd);
    if (system(build_cmd) != 0)
    {
        fprintf(stderr, "Build failed. Ensure required development packages are installed.\n");
        return 1;
    }

    printf("Running ./nid_system\n");
    return system("./nid_system");
#endif

    return 0;
}
