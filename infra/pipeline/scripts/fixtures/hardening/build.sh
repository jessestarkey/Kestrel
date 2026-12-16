#!/bin/sh
# Rebuilds the two fixtures test_binary_hardening.py reads. AP-2.2.3.
#
# Both come from hello.c, built on UBI 9 with GCC Toolset 14, the C and C++ toolchain the
# coding standard names. hardened.elf uses the c profile's flags from
# infra/policy/coding-standard/standard.yaml. bare.elf turns off every protection.
# Run inside registry.access.redhat.com/ubi9/ubi from this directory:
#   dnf -y install gcc-toolset-14-gcc gcc-toolset-14-binutils && sh build.sh
set -eu
# shellcheck source=/dev/null
. /opt/rh/gcc-toolset-14/enable
CFLAGS="-O2 -Wall -Wformat -Wformat=2 -Wconversion -Wimplicit-fallthrough -Werror=format-security -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=3 -D_GLIBCXX_ASSERTIONS -fstrict-flex-arrays=3 -fstack-clash-protection -fstack-protector-strong -fcf-protection=full -fPIE"
LDFLAGS="-pie -Wl,-z,nodlopen -Wl,-z,noexecstack -Wl,-z,relro -Wl,-z,now -Wl,--as-needed -Wl,--no-copy-dt-needed-entries"
# shellcheck disable=SC2086
gcc $CFLAGS $LDFLAGS -s -o hardened.elf hello.c
gcc -O2 -fno-stack-protector -U_FORTIFY_SOURCE -fcf-protection=none -no-pie -Wl,-z,norelro -Wl,-z,lazy -z execstack -s -o bare.elf hello.c
