cmake_minimum_required(VERSION 3.12)
include(../../../03-qemu-labs/tools/virt.cmake)
project(${APP} LANGUAGES C ASM) # 工程名及所用语言
set(CMAKE_BUILD_TYPE Debug) # 生成 Debug 版本

include_directories( # include 目录
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${CMAKE_CURRENT_SOURCE_DIR}/bsp
)

option(CONTROL "Run contrast case" OFF)
if(CONTROL)
    add_compile_definitions(OS_TICK_PER_SECOND=500)
endif()

option(USE_CVAL "Use absolute CNTP_CVAL_EL0 reload instead of relative CNTP_TVAL_EL0" OFF)
if(USE_CVAL)
    add_compile_definitions(OS_TIMER_USE_CVAL=1)
endif()

add_subdirectory(bsp) # 包含子文件夹的内容
add_subdirectory(kernel)

list(APPEND OBJS $<TARGET_OBJECTS:bsp> $<TARGET_OBJECTS:tick> $<TARGET_OBJECTS:hwi>)
add_executable(${APP} main.c ${OBJS}) # 可执行文件

set_property(TARGET ${APP} APPEND PROPERTY LINK_DEPENDS "${LDS}")
add_custom_command(
    TARGET ${APP}
    POST_BUILD
    COMMAND ${CMAKE_OBJCOPY} -O binary ${ELF_FILE} ${BIN_FILE}
)
