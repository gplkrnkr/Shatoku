#!/usr/bin/env python3
"""Generate the apktool project for the Android app in android/build/app.

The app is a single WebView activity (hand-written smali, no Gradle) that
opens docs/index.html from the app's assets.
Usage: python3 android/make_project.py <versionCode> <versionName>
"""
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "android" / "build" / "app"
PACKAGE = "in.shatoku.app"
MIN_SDK, TARGET_SDK = 24, 36
LIGHT_BG, DARK_BG = "#f3f5f9", "#10131a"  # match --paper in the page


def icon(size, path):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=(43, 86, 207, 255))
    m = int(s * 0.18); g = s - 2 * m; c = g / 6
    d.rectangle([m, m, m + g, m + g], fill=(255, 255, 255, 255))
    for i in range(1, 6):
        w = int(s * 0.022) if i in (2, 4) else int(s * 0.008)
        d.line([(m, m + i * c), (m + g, m + i * c)], fill=(27, 34, 50, 255), width=w)
        w = int(s * 0.022) if i == 3 else int(s * 0.008)
        d.line([(m + i * c, m), (m + i * c, m + g)], fill=(27, 34, 50, 255), width=w)
    for r, col in [(0, 1), (1, 4), (2, 2), (3, 5), (4, 0), (5, 3)]:
        cx = m + (col + .5) * c; cy = m + (r + .5) * c; rr = c * 0.28
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(43, 86, 207, 255))
    d.rectangle([m, m, m + g, m + g], outline=(27, 34, 50, 255), width=int(s * 0.025))
    im.resize((size, size), Image.LANCZOS).save(path)


def style(folder, parent, bg, light, v27):
    items = (f'    <item name="android:windowBackground">{bg}</item>\n'
             f'    <item name="android:statusBarColor">{bg}</item>\n'
             f'    <item name="android:navigationBarColor">{bg}</item>\n'
             f'    <item name="android:windowLightStatusBar">{light}</item>\n')
    if v27:
        items += f'    <item name="android:windowLightNavigationBar">{light}</item>\n'
    (P / "res" / folder).mkdir(parents=True, exist_ok=True)
    (P / "res" / folder / "styles.xml").write_text(
        f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        f'  <style name="AppTheme" parent="{parent}">\n{items}  </style>\n</resources>\n')


def main():
    vc, vn = sys.argv[1], sys.argv[2]
    docs = ROOT / "docs"
    if not (docs / "index.html").exists():
        sys.exit("docs/index.html missing: run python3 scripts/build_web.py first")
    shutil.rmtree(P, ignore_errors=True)
    (P / "assets").mkdir(parents=True)
    shutil.copy(docs / "index.html", P / "assets" / "index.html")
    shutil.copytree(docs / "fonts", P / "assets" / "fonts")

    for q, size in [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)]:
        (P / "res" / f"mipmap-{q}").mkdir(parents=True)
        icon(size, P / "res" / f"mipmap-{q}" / "ic_launcher.png")

    (P / "res" / "values").mkdir(parents=True, exist_ok=True)
    (P / "res" / "values" / "strings.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources><string name="app_name">Ṣaṭoku</string></resources>\n',
        encoding="utf-8")
    light, dark = "android:Theme.Material.Light.NoActionBar", "android:Theme.Material.NoActionBar"
    style("values", light, LIGHT_BG, "true", False)
    style("values-v27", light, LIGHT_BG, "true", True)
    style("values-night", dark, DARK_BG, "false", False)
    style("values-night-v27", dark, DARK_BG, "false", True)

    (P / "AndroidManifest.xml").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{PACKAGE}" android:versionCode="{vc}" android:versionName="{vn}">
  <application android:label="@string/app_name" android:icon="@mipmap/ic_launcher" android:theme="@style/AppTheme" android:allowBackup="true">
    <activity android:name=".MainActivity" android:exported="true" android:screenOrientation="portrait"
      android:configChanges="orientation|screenSize|keyboardHidden|keyboard|screenLayout|smallestScreenSize">
      <intent-filter>
        <action android:name="android.intent.action.MAIN"/>
        <category android:name="android.intent.category.LAUNCHER"/>
      </intent-filter>
    </activity>
  </application>
</manifest>
''')

    smali_dir = P / "smali" / Path(*PACKAGE.split("."))
    smali_dir.mkdir(parents=True)
    shutil.copy(ROOT / "android" / "MainActivity.smali", smali_dir / "MainActivity.smali")

    (P / "apktool.yml").write_text(f'''version: 2.9.3
apkFileName: Shatoku.apk
isFrameworkApk: false
usesFramework:
  ids:
  - 1
  tag: null
sdkInfo:
  minSdkVersion: {MIN_SDK}
  targetSdkVersion: {TARGET_SDK}
packageInfo:
  forcedPackageId: 127
  renameManifestPackage: null
versionInfo:
  versionCode: {vc}
  versionName: {vn}
resourcesAreCompressed: false
sharedLibrary: false
sparseResources: false
doNotCompress:
- resources.arsc
- png
- woff2
unknownFiles: {{}}
''')
    print(f"project ready in {P}")


if __name__ == "__main__":
    main()
