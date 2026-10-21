/* Minimal stand-in for Linux <asm/byteorder.h> so libpldm builds natively on macOS for fuzzing (little-endian hosts only: arm64, x86-64).
 * Little-endian host: conversions to/from little-endian are the identity. Only builtin macros are used, so it is safe inside extern "C". */
#pragma once
#define htole16(x) (x)
#define htole32(x) (x)
#define htole64(x) (x)
#define le16toh(x) (x)
#define le32toh(x) (x)
#define le64toh(x) (x)
#define __LITTLE_ENDIAN_BITFIELD 1
