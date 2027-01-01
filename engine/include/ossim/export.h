#ifndef OSSIM_EXPORT_H
#define OSSIM_EXPORT_H

/* Symbol visibility for the shared library (Windows needs explicit export). */
#if defined(_WIN32)
#  ifdef OSSIM_BUILDING_DLL
#    define OSSIM_API __declspec(dllexport)
#  else
#    define OSSIM_API __declspec(dllimport)
#  endif
#else
#  define OSSIM_API __attribute__((visibility("default")))
#endif

#endif /* OSSIM_EXPORT_H */
