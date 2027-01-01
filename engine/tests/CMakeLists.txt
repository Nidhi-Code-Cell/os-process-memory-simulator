# Every test is a plain C executable that uses assert() and returns 0 on success.
# Register a new test with: ossim_add_test(test_name)   (expects test_name.c)
function(ossim_add_test name)
  add_executable(${name} ${name}.c)
  target_link_libraries(${name} PRIVATE ossim)
  # Tests rely on assert(); keep it active in every build type.
  target_compile_options(${name} PRIVATE $<$<NOT:$<C_COMPILER_ID:MSVC>>:-UNDEBUG>)
  add_test(NAME ${name} COMMAND ${name})
endfunction()

ossim_add_test(test_smoke)
