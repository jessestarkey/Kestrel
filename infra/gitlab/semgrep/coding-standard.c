/* Test cases for coding-standard.yml. Each ruleid line must match and each ok line must not. */
#include <stdio.h>
#include <string.h>

void copy(char *dst, size_t size, const char *src) {
    // ruleid: kestrel-c-unbounded-string
    strcpy(dst, src);
    // ruleid: kestrel-c-unbounded-string
    sprintf(dst, "%s", src);
    // ok: kestrel-c-unbounded-string
    snprintf(dst, size, "%s", src);
}
