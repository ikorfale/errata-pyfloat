#include <stdio.h>
#include <stdlib.h>
double my_cbrt(double);
int main(void){ char id[64], op[32], a[64];
  while (scanf("%63s %31s %63s", id, op, a) == 3) printf("%s\t%a\n", id, my_cbrt(strtod(a, NULL))); }
