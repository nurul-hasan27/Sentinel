/* macOS has no <uchar.h>; libpldm only needs the char16_t type (a builtin in C++). */
#pragma once
#ifndef __cplusplus
#include <stdint.h>
typedef uint_least16_t char16_t;
typedef uint_least32_t char32_t;
#endif
