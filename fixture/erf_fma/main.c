#include <stdio.h>
#include <stdlib.h>
#include <string.h>
double my_erf(double), my_erfc(double);
/* families: erf, erfc, erfc_z (erfc(z)), half_erfc_z (0.5*erfc(z)) */
int main(void){ char id[64], op[32], a[64];
  while (scanf("%63s %31s %63s", id, op, a) == 3){ double x=strtod(a,NULL), r;
    if(!strcmp(op,"erf")) r=my_erf(x); else if(!strcmp(op,"erfc")||!strcmp(op,"erfc_z")) r=my_erfc(x);
    else if(!strcmp(op,"half_erfc_z")) r=0.5*my_erfc(x);
    else if(!strcmp(op,"cdf")){ volatile double s=1.0*1.4142135623730951; r=0.5*my_erfc((0.0-x)/s);} else continue;
    printf("%s\t%a\n", id, r);} }
