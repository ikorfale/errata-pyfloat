/* Minimal stand-ins for glibc-internal headers so sysdeps/ieee754/dbl-64/s_erf.c (2.39) builds as a plain C file. */
#include <stdint.h>
#include <string.h>
#include <errno.h>
#include <math.h>
#define GET_HIGH_WORD(i,d) do{ uint64_t u_; double d_=(d); memcpy(&u_,&d_,8); (i)=(int32_t)(u_>>32);}while(0)
#define SET_LOW_WORD(d,v) do{ uint64_t u_; memcpy(&u_,&(d),8); u_=(u_&0xffffffff00000000ULL)|(uint32_t)(v); memcpy(&(d),&u_,8);}while(0)
#define __ieee754_exp exp
#define __set_errno(e) (errno=(e))
#define math_narrow_eval(x) (x)
#define math_check_force_underflow(x) ((void)0)
#define FIX_INT_FP_CONVERT_ZERO 0
#define libm_alias_double(a,b)
