#include <stdio.h>
int main(void) {
    double x = 0.0;
    double y = 0.0;
    double z = 0.0;
    double result = 0.0;
    double t1 = 0.0;
    double t2 = 0.0;
    double t3 = 0.0;
    double t4 = 0.0;
    double t5 = 0.0;
    x = 10;
    y = 5;
    z = 2.5;
    result = 0;
    t1 = 10;
    t2 = 20;
    result = 20;
    printf("%g\n", (double)(result));
    t3 = 1;
    if (!(t3)) goto L1;
    printf("%g\n", (double)(100));
    goto L2;
    L1: ;
    printf("%g\n", (double)(0));
    L2: ;
    L3: ;
    t4 = (x > 0);
    if (!(t4)) goto L4;
    t5 = (x - 1);
    x = t5;
    goto L3;
    L4: ;
    printf("%g\n", (double)(x));
    printf("%g\n", (double)(z));
    return 0;
}
