#!/usr/bin/env bash
# Build the Play bundle (.aab) and an installable APK for Ṣaṭoku.
#
# Usage:  android/build.sh <versionCode> <versionName>
#   e.g.  android/build.sh 2 1.1
#
# Signing: set SHATOKU_KEYSTORE (path to your .jks) and SHATOKU_KEY_PASS.
# The keystore is never kept in this repo.
# Needs: Java 17+, Python 3 with Pillow, curl, unzip, zip.
set -euo pipefail
cd "$(dirname "$0")/.."

VC=${1:?versionCode}; VN=${2:?versionName}
: "${SHATOKU_KEYSTORE:?set SHATOKU_KEYSTORE to your upload keystore}"
: "${SHATOKU_KEY_PASS:?set SHATOKU_KEY_PASS}"
ALIAS=${SHATOKU_KEY_ALIAS:-upload}

T=android/tools; B=android/build; OUT=android/dist
mkdir -p "$T" "$B" "$OUT"

# 1. Tools (downloaded once, pinned versions)
fetch() { [ -f "$T/$1" ] || curl -fsSL -o "$T/$1" "$2"; }
fetch apktool.jar   https://github.com/iBotPeaches/Apktool/releases/download/v2.9.3/apktool_2.9.3.jar
fetch bundletool.jar https://github.com/google/bundletool/releases/download/1.17.2/bundletool-all-1.17.2.jar
[ -x "$T/aapt2" ] || { unzip -o -q -j "$T/apktool.jar" prebuilt/linux/aapt2_64 -d "$T" && mv "$T/aapt2_64" "$T/aapt2" && chmod +x "$T/aapt2"; }
APKTOOL="java -jar $T/apktool.jar"; BUNDLETOOL="java -jar $T/bundletool.jar"; AAPT2=$T/aapt2

# 2. Page and Android project
python3 scripts/build_web.py
python3 android/make_project.py "$VC" "$VN"

# 3. Compile code with apktool (smali -> classes.dex); this also installs
#    apktool's framework, which aapt2 links against below.
$APKTOOL b "$B/app" -o "$B/raw.apk" >/dev/null
FW=$(ls ~/.local/share/apktool/framework/1.apk)

# 4. Resources in Play's proto format, then the bundle
rm -rf "$B/aab" && mkdir -p "$B/aab/base/manifest" "$B/aab/base/dex"
$AAPT2 compile --dir "$B/app/res" -o "$B/aab/res.zip"
$AAPT2 link --proto-format -o "$B/aab/proto.apk" -I "$FW" --manifest "$B/app/AndroidManifest.xml" \
  --min-sdk-version 24 --target-sdk-version 36 --version-code "$VC" --version-name "$VN" \
  --no-compile-sdk-metadata -A "$B/app/assets" "$B/aab/res.zip"
( cd "$B/aab" && unzip -q proto.apk -d p \
  && mv p/AndroidManifest.xml base/manifest/ && mv p/resources.pb p/res p/assets base/ \
  && unzip -q -j ../raw.apk classes.dex -d base/dex \
  && (cd base && zip -q -r ../base.zip .) )
$BUNDLETOOL build-bundle --modules="$B/aab/base.zip" --output="$B/unsigned.aab"

# 5. Sign the bundle, then derive a universal APK from it
rm -f "$OUT/Shatoku.aab" "$OUT/Shatoku.apk" "$B/u.apks"
jarsigner -keystore "$SHATOKU_KEYSTORE" -storepass "$SHATOKU_KEY_PASS" -sigalg SHA256withRSA -digestalg SHA-256 \
  -signedjar "$OUT/Shatoku.aab" "$B/unsigned.aab" "$ALIAS" >/dev/null
$BUNDLETOOL validate --bundle="$OUT/Shatoku.aab" >/dev/null
$BUNDLETOOL build-apks --bundle="$OUT/Shatoku.aab" --output="$B/u.apks" --mode=universal \
  --ks="$SHATOKU_KEYSTORE" --ks-key-alias="$ALIAS" --ks-pass=pass:"$SHATOKU_KEY_PASS"
unzip -o -q "$B/u.apks" universal.apk -d "$B" && mv "$B/universal.apk" "$OUT/Shatoku.apk"
echo "Done: $OUT/Shatoku.aab and $OUT/Shatoku.apk (version $VN, code $VC)"
