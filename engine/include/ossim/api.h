#ifndef OSSIM_API_H
#define OSSIM_API_H

/*
 * Public entry points of the engine. The Python bridge (CFFI) reads this
 * header, so keep declarations simple: no macros in signatures other than
 * OSSIM_API, no function-like macros.
 * Later phases add run functions here, e.g. ossim_run_fcfs(...).
 */

#include "ossim/export.h"
#include "ossim/types.h"

/* Returns a static, NUL-terminated version string such as "0.1.0". */
OSSIM_API const char *ossim_version(void);

#endif /* OSSIM_API_H */
