"""Derive the GDPixHawk6C bring-up board in a disposable pinned NuttX tree."""
from pathlib import Path
import re
import shutil

base = Path("nuttx/boards")
src = base / "arm/gd32h7/gd32h757zm-start"
dst = src.with_name("gdpixhawk6c")
shutil.copytree(src, dst)
k = base / "Kconfig"
s = k.read_text()
s = s.replace("config ARCH_BOARD_GD32H757ZM_START", '''config ARCH_BOARD_GDPIXHAWK6C
        bool "GRIFFON GDPixHawk6C (GD32H757VMT6)"
        depends on ARCH_CHIP_GD32H757

config ARCH_BOARD_GD32H757ZM_START''')
s = s.replace('default "gd32h757zm-start"', 'default "gdpixhawk6c" if ARCH_BOARD_GDPIXHAWK6C\n\tdefault "gd32h757zm-start"')
k.write_text(s.replace("if ARCH_BOARD_GD32H757ZM_START\n", "if ARCH_BOARD_GD32H757ZM_START || ARCH_BOARD_GDPIXHAWK6C\n"))
choices = src / "Kconfig"
choices.write_text(choices.read_text().replace(
    "if ARCH_BOARD_GD32H757ZM_START", "if ARCH_BOARD_GD32H757ZM_START || ARCH_BOARD_GDPIXHAWK6C"))
cfg = dst / "configs/nsh/defconfig"
lines = cfg.read_text().splitlines()
keep = [x for x in lines if x.startswith("CONFIG_") and not x.startswith(
    ("CONFIG_GD32H7_", "CONFIG_USART0_", "CONFIG_ARCH_BOARD", "CONFIG_PWM=",
     "CONFIG_WATCHDOG=", "CONFIG_RTC", "CONFIG_CAN", "CONFIG_DEV_",
     "CONFIG_MMCSD", "CONFIG_ADC=", "CONFIG_ANALOG=", "CONFIG_DAC="))]
cfg.write_text("\n".join(keep) + '''
CONFIG_ARCH_BOARD_GDPIXHAWK6C=y
CONFIG_ARCH_BOARD="gdpixhawk6c"
CONFIG_GD32H7_600MHZ=y
CONFIG_GD32H7_PLL_HXTAL=y
CONFIG_GD32H7_PMU=y
CONFIG_GD32H7_USART2=y
CONFIG_USART2_SERIAL_CONSOLE=y
CONFIG_USART2_BAUD=115200
''')
h = dst / "include/board.h"
s = h.read_text()
s = s[:s.index("/* USART0 is wired")] + '''
/* PCB debug connector, PD8 TX / PD9 RX. */
#define GPIO_USART2_TX (GPIO_CFG_MODE_AF | GPIO_CFG_PUPD_PULLUP | GPIO_CFG_AF_7 | GPIO_CFG_PORT_D | GPIO_CFG_PIN_8)
#define GPIO_USART2_RX (GPIO_CFG_MODE_AF | GPIO_CFG_PUPD_PULLUP | GPIO_CFG_AF_7 | GPIO_CFG_PORT_D | GPIO_CFG_PIN_9)
#if GD32_HXTAL_FREQUENCY / GD32_PLL0PSC * GD32_PLL0N / GD32_PLL0P != 600000000ul
#  error Invalid GDPixHawk6C PLL settings
#endif
#endif
'''
s = re.sub(r'#if defined\(CONFIG_GD32H7_600MHZ\).*?#\s*define GD32_SYSCLK_FREQUENCY\s+600000000ul',
           '''#if defined(CONFIG_GD32H7_600MHZ)
#  define GD32_PLL0PSC 4
#  define GD32_PLL0N 150
#  define GD32_PLL0P 1
#  define GD32_PLL0Q 4
#  define GD32_PLL0R 2
#  define GD32_SYSCLK_FREQUENCY 600000000ul''', s, count=1, flags=re.S)
s = s.replace("25000000", "16000000").replace("25MHz", "16MHz").replace("GD32H757ZM-START", "GDPixHawk6C")
s = re.sub(r'(PLL0PSC\s+:\s+)5', r'\g<1>4', s)
s = re.sub(r'(PLL0N\s+:\s+)120', r'\g<1>150', s)
h.write_text(s)
