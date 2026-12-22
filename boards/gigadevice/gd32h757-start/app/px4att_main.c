#include <stdio.h>
extern int px4_attitude_check(void);

int main(int argc, char **argv)
{
  int result = px4_attitude_check();
  printf("PX4 attitude check: %d\n", result);
  return result;
}
