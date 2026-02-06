/* Wrapper pyconfig.h for ARM cross-compilation
 * This file wraps the original x86_64 pyconfig.h and overrides
 * platform-specific definitions for ARM 32-bit
 */

#ifndef Py_PYCONFIG_WRAPPER_H
#define Py_PYCONFIG_WRAPPER_H

// 首先包含原始的pyconfig.h
#include_next <pyconfig.h>

// 然后针对ARM交叉编译覆盖关键定义
#ifdef __arm__

// 覆盖x86_64的SIZEOF定义为ARM 32位的值
#ifdef SIZEOF_LONG
#undef SIZEOF_LONG
#endif
#define SIZEOF_LONG 4

#ifdef SIZEOF_VOID_P
#undef SIZEOF_VOID_P
#endif
#define SIZEOF_VOID_P 4

#ifdef SIZEOF_SIZE_T
#undef SIZEOF_SIZE_T
#endif
#define SIZEOF_SIZE_T 4

#ifdef SIZEOF_TIME_T
#undef SIZEOF_TIME_T
#endif
#define SIZEOF_TIME_T 4

#ifdef SIZEOF_OFF_T
#undef SIZEOF_OFF_T
#endif
#define SIZEOF_OFF_T 4

#ifdef SIZEOF_FPOS_T
#undef SIZEOF_FPOS_T
#endif
#define SIZEOF_FPOS_T 4

#ifdef SIZEOF_PTHREAD_T
#undef SIZEOF_PTHREAD_T
#endif
#define SIZEOF_PTHREAD_T 4

// 确保使用32位指针
#ifdef SIZEOF_UINTPTR_T
#undef SIZEOF_UINTPTR_T
#endif
#define SIZEOF_UINTPTR_T 4

// 清除64位标志
#ifdef _LP64
#undef _LP64
#endif

#ifdef __LP64__
#undef __LP64__
#endif

#endif // __arm__

#endif // Py_PYCONFIG_WRAPPER_H
