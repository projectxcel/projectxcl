#!/usr/bin/env bash
# Cross-compiles XCL Core (daemon, CLI and Qt wallet) for 64-bit Windows inside
# Ubuntu 18.04, whose MinGW (gcc 7) matches the bundled Qt 5.9.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y build-essential libtool autotools-dev automake pkg-config bsdmainutils curl ca-certificates git python3 cmake zip nsis g++-mingw-w64-x86-64
update-alternatives --set x86_64-w64-mingw32-gcc /usr/bin/x86_64-w64-mingw32-gcc-posix
update-alternatives --set x86_64-w64-mingw32-g++ /usr/bin/x86_64-w64-mingw32-g++-posix
HOST=x86_64-w64-mingw32
PATH=$(echo "$PATH" | sed -e 's/:\/mnt.*//g')   # keep Windows paths out (WSL-safe)
make -C depends -j"$(nproc)" HOST=$HOST NO_ZMQ=1 NO_UPNP=1
./autogen.sh
CONFIG_SITE="$PWD/depends/$HOST/share/config.site" ./configure --prefix=/ --disable-tests --disable-bench --enable-reduce-exports
make -j"$(nproc)"
VERSION=$(grep -m1 PACKAGE_VERSION src/config/bitcoin-config.h | cut -d'"' -f2)
OUT=projectxcl-${VERSION}-win64
rm -rf dist && mkdir -p dist/$OUT
make install DESTDIR="$PWD/dist/$OUT"
x86_64-w64-mingw32-strip dist/$OUT/bin/*.exe || true
make deploy && cp projectxcl-*-win64-setup*.exe dist/ || echo "installer step failed; zip still produced"
(cd dist && zip -qr $OUT.zip $OUT)
ls -la dist
