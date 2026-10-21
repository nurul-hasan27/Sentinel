// libpldm's C headers pull <stddef.h> inside extern "C"; with libc++ that breaks unless the C++ headers were already included.
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <memory>
#include <string>
#include <vector>
