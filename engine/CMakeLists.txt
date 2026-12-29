cmake_minimum_required(VERSION 3.16)
project(ossim VERSION 0.1.0 LANGUAGES C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

if(MSVC)
  add_compile_options(/W4 /WX)
else()
  add_compile_options(-Wall -Wextra -Wpedantic -Werror)
endif()

# Add new source files here as algorithms are implemented.
set(OSSIM_SOURCES
  src/api.c
)

add_library(ossim SHARED ${OSSIM_SOURCES})
target_include_directories(ossim PUBLIC include)
target_compile_definitions(ossim PRIVATE OSSIM_BUILDING_DLL)
set_target_properties(ossim PROPERTIES C_VISIBILITY_PRESET default)

enable_testing()
add_subdirectory(tests)
