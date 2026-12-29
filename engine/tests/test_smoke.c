#include <assert.h>
#include <string.h>

#include "ossim/api.h"

int main(void)
{
    const char *v = ossim_version();
    assert(v != NULL);
    assert(strcmp(v, "0.1.0") == 0);
    return 0;
}
