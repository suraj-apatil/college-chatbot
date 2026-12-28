#include<stdio.h>
#include<math.h>
int main()
{
    float a,b,c,disc,root1,root2;
    printf("Enter coefficients of quadratic equation (a,b,c): ");
    scanf("%f %f %f",&a,&b,&c);
    if (a==0 && b==0)
{
    printf("Invalid coefficients!\n");
    }
    else if (a==0)
    \\ Linear equation bx+c=0
     root1=-c/b;
     printf("linear coefficient is: %.2f\n", root1);
     {
        else 
        \\Quadratic equation 
        disc=b*b-4*a*c;
        printf("disccriminant is:%.2f\n",disc);
        if (disc>0)
        {
            root1=(-b+sqrt(disc))/(2*a);
            root2=(-b-sqrt(disc))/(2*a);
            printf("Roots are real and different: %.2f and %.2f\n",root1,root2);
        }
        else if (disc==0)
        {
            root1=root2=-b/(2*a);
            printf("Roots are real and same: %.2f and %.2f\n",root1,root2);
        }
        else
        {
            float realPart= -b/(2*a);
            float imagPart= sqrt(-disc)/(2*a);
            printf("Roots are complex: %.2f + %.2fi and %.2f - %.2fi\n",realPart,imagPart,realPart,imagPart);
        }           
     }
} 