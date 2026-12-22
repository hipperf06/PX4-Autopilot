#include <AttitudeControl.hpp>
#include <cmath>

extern "C" int px4_attitude_check()
{
    AttitudeControl control;
    control.setProportionalGain({4.f, 4.f, 2.f}, 1.f);
    control.setRateLimit({1.f, 1.f, 1.f});
    const matrix::Quatf level(1.f, 0.f, 0.f, 0.f);
    if (!control.setAttitudeSetpoint(level, 0.f) ||
        !(control.update(level).norm() < 1e-5f)) return 1;
    if (control.setAttitudeSetpoint({0.f, 0.f, 0.f, 0.f}, 0.f)) return 2;
    if (!control.setAttitudeSetpoint(matrix::Quatf(matrix::Eulerf(0.6f, 0.f, 0.f)), 0.f)) return 3;
    const auto rate = control.update(level);
    return (std::fabs(rate(0) - 1.f) < 1e-5f &&
            std::fabs(rate(1)) < 1e-5f && std::fabs(rate(2)) < 1e-5f) ? 0 : 4;
}
#ifdef HOST_TEST
int main() { return px4_attitude_check(); }
#endif
