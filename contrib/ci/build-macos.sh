#!/usr/bin/env bash
# Builds XCL Core (daemon, CLI and Qt wallet) natively on a GitHub macOS runner.
#  - boost, Berkeley DB 4.8 and libevent come from depends (static, wallet-compatible)
#  - Qt 5.15 and libqrencode come from Homebrew; macdeployqt bundles them into the app
# Output in dist/: projectxcl-<ver>-macos-<arch>.dmg and projectxcl-<ver>-macos-<arch>.tar.gz
set -euo pipefail

ARCH=$(uname -m)                       # arm64 or x86_64
if [ "$ARCH" = arm64 ]; then HOST=aarch64-apple-darwin; else HOST=x86_64-apple-darwin; fi
NPROC=$(sysctl -n hw.ncpu)

# --overwrite: Intel runners get no Homebrew bottles (Tier 3) and linking can collide with preinstalled files
brew install --overwrite automake libtool pkg-config qt@5 qrencode coreutils >/dev/null
QT=$(brew --prefix qt@5)
QR=$(brew --prefix qrencode)

# Modern Apple clang + boost 1.70 headers in C++17: keep std::unary_function available.
export CXXFLAGS_EXTRA="-D_LIBCPP_ENABLE_CXX17_REMOVED_UNARY_BINARY_FUNCTION -DBOOST_NO_CXX98_FUNCTION_BASE -Wno-enum-constexpr-conversion"

make -C depends -j"$NPROC" HOST=$HOST NO_QT=1 NO_ZMQ=1 NO_UPNP=1 NO_NATPMP=1 darwin_native_packages=
DP="$PWD/depends/$HOST"

# depends' config.site pins pkg-config to the depends prefix; add Homebrew Qt and qrencode.
sed -i '' -e "s#^export PKG_CONFIG_LIBDIR=\"\${depends_prefix}/lib/pkgconfig\"#export PKG_CONFIG_LIBDIR=\"\${depends_prefix}/lib/pkgconfig:$QT/lib/pkgconfig:$QR/lib/pkgconfig\"#" \
  -e "s#^export PKG_CONFIG_PATH=\"\${depends_prefix}/share/pkgconfig:\${depends_prefix}/lib/pkgconfig\"#export PKG_CONFIG_PATH=\"\${depends_prefix}/share/pkgconfig:\${depends_prefix}/lib/pkgconfig:$QT/lib/pkgconfig:$QR/lib/pkgconfig\"#" \
  -e 's#^PKG_CONFIG="$(which pkg-config) --static"#PKG_CONFIG="$(which pkg-config)"#' \
  "$DP/share/config.site"
grep -n "PKG_CONFIG" "$DP/share/config.site"

./autogen.sh
CONFIG_SITE="$DP/share/config.site" ./configure --prefix=/ \
  --disable-tests --disable-bench --enable-reduce-exports \
  --with-gui=qt5 --with-qrencode \
  --with-qt-bindir="$QT/bin" --with-qt-plugindir="$QT/plugins" --with-qt-translationdir="$QT/translations" \
  CPPFLAGS="$CXXFLAGS_EXTRA" OBJCXXFLAGS="-std=c++17"
make -j"$NPROC"

VERSION=$(grep -m1 PACKAGE_VERSION src/config/bitcoin-config.h | cut -d'"' -f2)
OUT=projectxcl-${VERSION}-macos-${ARCH}
rm -rf dist && mkdir -p dist/$OUT

# Command-line tools
make install DESTDIR="$PWD/dist/$OUT"
rm -f dist/$OUT/bin/projectxcl-qt
strip dist/$OUT/bin/* || true
codesign --force -s - dist/$OUT/bin/*
(cd dist && tar czf $OUT.tar.gz $OUT)

# Qt wallet app + dmg
make appbundle
APP=Projectxcl-Qt.app
"$QT/bin/macdeployqt" "$APP" -always-overwrite
codesign --force --deep -s - "$APP"         # ad-hoc signature, required on Apple Silicon
codesign --verify --deep --strict "$APP"
mkdir -p dmgroot && cp -R "$APP" dmgroot/ && ln -s /Applications dmgroot/Applications
hdiutil create -volname "XCL Core $VERSION" -srcfolder dmgroot -ov -format UDZO dist/$OUT.dmg
ls -la dist
otool -L "$APP/Contents/MacOS/Projectxcl-Qt" | head -20
vtool -show-build "$APP/Contents/MacOS/Projectxcl-Qt" 2>/dev/null | grep -i minos || true
echo "== minimum macOS of bundled frameworks"
for f in "$APP"/Contents/Frameworks/*.framework/Versions/5/* "$APP"/Contents/Frameworks/*.dylib; do
  [ -f "$f" ] && echo "$(basename "$f"): $(vtool -show-build "$f" 2>/dev/null | awk '/minos/{print $2; exit}')"
done | sort -u -t: -k2 | head -20
