/* Wrapper pyport.h for ARM cross-compilation
 * This file wraps the original pyport.h and fixes LONG_BIT issues
 */

#ifndef Py_PYPORT_WRAPPER_H
#define Py_PYPORT_WRAPPER_H

// ARM交叉编译修复
#ifdef __arm__

// 在包含真正的pyport.h之前，确保LONG_BIT和SIZEOF_LONG匹配
// 强制重新定义LONG_BIT使其与ARM 32位的SIZEOF_LONG=4匹配
#include <limits.h>

#ifdef LONG_BIT
#undef LONG_BIT
#endif
// 根据SIZEOF_LONG计算LONG_BIT
// ARM 32位：SIZEOF_LONG=4 (在pyconfig中定义为8，但我们覆盖为4)
// 所以 LONG_BIT = 8 * 4 = 32
#ifndef SIZEOF_LONG
#define SIZEOF_LONG 4
#endif
#define LONG_BIT (8 * SIZEOF_LONG)

#endif // __arm__

// 包含真正的pyport.h
#include_next <pyport.h>

#endif // Py_PYPORT_WRAPPER_H
