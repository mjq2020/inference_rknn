#ifndef CROSS_COMPILE_FIX_H
#define CROSS_COMPILE_FIX_H

// 交叉编译修复头文件
// 用于解决x86_64 Python头文件在ARM平台交叉编译时的LONG_BIT冲突
//
// 策略：在包含任何Python头文件之前，重新定义关键的宏
// 使得Python认为它在一个ARM 32位平台上编译

#ifdef __arm__

// 1. 清除所有x86_64定义
#ifdef __x86_64__
#undef __x86_64__
#endif

#ifdef __amd64__
#undef __amd64__
#endif

#ifdef _LP64
#undef _LP64
#endif

// 2. 确保WORDSIZE正确
#ifndef __WORDSIZE
#define __WORDSIZE 32
#endif

// 3. ARM标识
#ifndef __ARM_ARCH_7A__
#define __ARM_ARCH_7A__ 1
#endif

#endif // __arm__

#endif // CROSS_COMPILE_FIX_H
