/* Keep all dependency discovery and compiler flags in run.sh. */
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
#ifdef _WIN32
    /* Use the same MSYS2 environment as the Windows launcher. */
    const char *command = "call run.bat";
#else
    const char *command = "bash ./run.sh";
#endif
    if (system(command) != 0) {
        fputs("The registry launcher failed. Check the build output above.\n", stderr);
        return EXIT_FAILURE;
    }
    return EXIT_SUCCESS;
}
