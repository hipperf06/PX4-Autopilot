#!/usr/bin/env bash
set -euo pipefail
board=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$board/../../.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
out="$root/build/gd32h757-bench"
cd "$work"
ctl="$root/src/modules/mc_att_control/AttitudeControl"
common=(-std=gnu++17 -O2 -DNDEBUG -I"$board" -I"$root/src/lib" -I"$ctl")
g++ "${common[@]}" -DHOST_TEST "$board/test.cpp" "$ctl/AttitudeControl.cpp" -o host-test
./host-test
cpu=(-mcpu=cortex-m7 -mthumb -mfpu=fpv5-d16 -mfloat-abi=hard)
arm-none-eabi-g++ "${common[@]}" "${cpu[@]}" -fno-exceptions -fno-rtti -ffunction-sections -fdata-sections -c "$board/test.cpp" "$ctl/AttitudeControl.cpp"

checkout() {
  git init -q "$1"
  git -C "$1" fetch --depth 1 "$2" "$3"
  git -C "$1" checkout -q --detach FETCH_HEAD
  test "$(git -C "$1" rev-parse HEAD)" = "$3"
  git -C "$1" apply "$board/$1.patch"
}
checkout nuttx https://github.com/hipperf06/nuttx.git 01fba7eec97ad7cbfad02bf325e58035cbb750d5
checkout apps https://github.com/PX4/NuttX-apps.git 4319b404bcfd5df1d363cb6456ed6e8977199b67
cp -R "$board/app" apps/examples/px4att
(cd nuttx && ./tools/configure.sh -l gd32h757zm-start:nsh)
grep -qx CONFIG_ARCH_CHIP_GD32H757=y nuttx/.config
make -C nuttx -j6 EXTRA_OBJS="$PWD/test.o $PWD/AttitudeControl.o"
arm-none-eabi-size nuttx/nuttx.elf
arm-none-eabi-nm -C nuttx/nuttx.elf > symbols
grep ' T px4att_main$' symbols
grep ' T AttitudeControl::update(' symbols
mkdir -p "$out"
cp nuttx/nuttx.{elf,bin,hex,map} "$out/"
git -C "$root" rev-parse HEAD > "$out/PX4_REVISION"
cd "$out"
sha256sum nuttx.{elf,bin,hex,map} PX4_REVISION > SHA256SUMS
sha256sum -c SHA256SUMS
