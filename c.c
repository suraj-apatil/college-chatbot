#include <math.h>
#include <stdio.h>

int main(void)
{
    double a, b, c;
    double discriminant, root1, root2;

    printf("Enter coefficients of the equation (a, b, c): ");
    if (scanf("%lf %lf %lf", &a, &b, &c) != 3) {
        fprintf(stderr, "Invalid input. Enter three numeric coefficients.\n");
        return 1;
    }
    if (!isfinite(a) || !isfinite(b) || !isfinite(c)) {
        fprintf(stderr, "Coefficients must be finite numbers.\n");
        return 1;
    }

    if (a == 0.0) {
        if (b == 0.0) {
            if (c == 0.0) {
                printf("Every value of x is a solution.\n");
            } else {
                printf("There is no solution.\n");
            }
            return 0;
        }

        printf("Linear equation root: %.2f\n", -c / b);
        return 0;
    }

    discriminant = b * b - 4.0 * a * c;
    printf("Discriminant: %.2f\n", discriminant);

    if (discriminant > 0.0) {
        root1 = (-b + sqrt(discriminant)) / (2.0 * a);
        root2 = (-b - sqrt(discriminant)) / (2.0 * a);
        printf("Roots are real and different: %.2f and %.2f\n", root1, root2);
    } else if (discriminant == 0.0) {
        root1 = -b / (2.0 * a);
        printf("Roots are real and equal: %.2f and %.2f\n", root1, root1);
    } else {
        double real_part = -b / (2.0 * a);
        double imaginary_part = sqrt(-discriminant) / fabs(2.0 * a);
        printf("Roots are complex: %.2f + %.2fi and %.2f - %.2fi\n",
               real_part, imaginary_part, real_part, imaginary_part);
    }

    return 0;
}
