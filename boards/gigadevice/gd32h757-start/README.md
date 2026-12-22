# GD32H757ZM-START bench firmware

Run `bash boards/gigadevice/gd32h757-start/build.sh` from a clean PX4 checkout on Ubuntu 24.04 with the packages in the GD32 workflow. The script fetches pinned NuttX and Apps revisions into a temporary directory and applies only the board patches. Outputs go to build/gd32h757-bench.

The host and Cortex-M7 use the same PX4 AttitudeControl source. At the NSH prompt run `px4att`. Expect code 0. Codes 1–4 indicate a failed level response, zero quaternion rejection, roll command acceptance or rate saturation check, respectively. No actuator commands are issued.

This standalone NSH target does not boot PX4 services. Board-specific clocks, pins, sensors, HRT, uORB and actuator integration require further validation before flight use. Do not deploy these binaries to a flight controller.

CI verifies the host test, firmware symbols and checksums. Tags matching gd32-bench-v* publish a GitHub prerelease after the build passes.
