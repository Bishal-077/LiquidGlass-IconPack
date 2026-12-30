#!/usr/bin/env bash
set -euo pipefail

ROOT="/home/antigravity/LiquidGlassIconPack"
SDK="/opt/android-sdk"
BT="$SDK/build-tools/35.0.0"
PLATFORM="$SDK/platforms/android-35/android.jar"
BUILD="$ROOT/build"
SRC="$ROOT/src/main"
OUT_APK="$ROOT/LiquidGlass-IconPack.apk"
KEYSTORE="$ROOT/liquidglass-debug.jks"

rm -rf "$BUILD"
mkdir -p "$BUILD/compiled_res" "$BUILD/gen" "$BUILD/classes" "$BUILD/dex"

echo "1/6 Compiling resources with aapt2..."
"$BT/aapt2" compile --dir "$SRC/res" -o "$BUILD/compiled_res.zip"

echo "2/6 Linking resources and generating R.java..."
"$BT/aapt2" link \
  --auto-add-overlay \
  -I "$PLATFORM" \
  --manifest "$SRC/AndroidManifest.xml" \
  -A "$SRC/assets" \
  --java "$BUILD/gen" \
  --min-sdk-version 24 \
  --target-sdk-version 35 \
  --version-code 4 \
  --version-name "4.0.0" \
  -o "$BUILD/unaligned.apk" \
  "$BUILD/compiled_res.zip"

echo "3/6 Compiling Java sources with javac..."
javac \
  --release 11 \
  -cp "$PLATFORM" \
  -d "$BUILD/classes" \
  "$BUILD/gen/com/bishal/liquidglass/icons/R.java" \
  "$SRC/java/com/bishal/liquidglass/icons/LiquidGlassWallpaperService.java" \
  "$SRC/java/com/bishal/liquidglass/icons/MainActivity.java"

echo "4/6 Converting bytecode to DEX with d8..."
mapfile -t CLASS_FILES < <(find "$BUILD/classes" -name '*.class')
"$BT/d8" --release --min-api 24 --lib "$PLATFORM" --output "$BUILD/dex" "${CLASS_FILES[@]}"

echo "5/6 Packaging classes.dex & aligning APK..."
(cd "$BUILD/dex" && zip -q -u "$BUILD/unaligned.apk" classes.dex)
"$BT/zipalign" -f -p 4 "$BUILD/unaligned.apk" "$BUILD/aligned.apk"

if [ ! -f "$KEYSTORE" ]; then
  keytool -genkeypair -v \
    -keystore "$KEYSTORE" \
    -storepass liquidglass \
    -keypass liquidglass \
    -alias liquidglass \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=Liquid Glass Icon Pack, O=Bishal, C=IN" >/dev/null 2>&1
fi

echo "6/6 Signing APK with apksigner..."
"$BT/apksigner" sign \
  --ks "$KEYSTORE" \
  --ks-pass pass:liquidglass \
  --key-pass pass:liquidglass \
  --ks-key-alias liquidglass \
  --out "$OUT_APK" \
  "$BUILD/aligned.apk"

"$BT/apksigner" verify --verbose "$OUT_APK" | head -n 6
echo "SUCCESS! Built APK: $OUT_APK ($(du -h "$OUT_APK" | cut -f1))"
