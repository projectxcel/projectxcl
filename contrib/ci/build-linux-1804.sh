#!/usr/bin/env bash
# Builds XCL Core inside Ubuntu 18.04 so the binaries run on 18.04 and newer
# (glibc 2.27+). Run from the repo root inside an ubuntu:18.04 container.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y build-essential libtool autotools-dev automake pkg-config bsdmainutils curl ca-certificates git python3 cmake zip
HOST=x86_64-pc-linux-gnu
make -C depends -j"$(nproc)" HOST=$HOST NO_QT=1 NO_ZMQ=1 NO_UPNP=1
./autogen.sh
CONFIG_SITE="$PWD/depends/$HOST/share/config.site" ./configure --prefix=/ --disable-tests --disable-bench --without-gui --enable-reduce-exports LDFLAGS=-static-libstdc++
make -j"$(nproc)"
VERSION=$(grep -m1 PACKAGE_VERSION src/config/bitcoin-config.h | cut -d'"' -f2)
OUT=projectxcl-${VERSION}-linux-x86_64
rm -rf dist && mkdir -p dist/$OUT
make install DESTDIR="$PWD/dist/$OUT"
strip dist/$OUT/bin/* || true
(cd dist && tar czf $OUT.tar.gz $OUT)
ls -la dist
