# GRIFFON GDPixHawk6C bring-up

Run from the PX4 repository root on Ubuntu 24.04 with the dependencies in .github/workflows/gd32-bench.yml.

```sh
bash boards/gigadevice/gd32h757-start/build.sh griffon_gdpixhawk6c_bringup
cd build/griffon_gdpixhawk6c_bringup
sha256sum -c SHA256SUMS
```

The target derives a dedicated NuttX board from the pinned H757 port in a disposable checkout. The GD32H757VMT6 uses a 16 MHz crystal and PLL0 dividers 4 / 150 / 1 (600 MHz target). The NSH console is USART2 on PD8 TX and PD9 RX, 115200 8N1. Use the NSH command px4att to run the PX4 controller checks. Expected result is 0.

This is a direct-link image at 0x08000000. It has no bootloader offset. Do not overwrite an existing bootloader. Clock, memory and console operation require hardware checks. PWM, I/O MCU communications and sensor startup are disabled. No PX4 flight services run. The IMU daughterboard specifies IIM-42652 despite the mainboard's ICM42688 net labels. Verify identity and orientation before enabling drivers.
