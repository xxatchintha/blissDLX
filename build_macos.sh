#!/bin/bash
# Run with bash build_macos.sh from your Apple Silicon checkout.
set -euo pipefail
cd "$(dirname "$0")"
fail() { echo "Build stopped: $*" >&2; exit 1; }
[[ "$(uname -s)" == Darwin ]] || fail "Run this script on macOS."
py="$PWD/.venv/bin/python"
[[ -x "$py" ]] || py="$(command -v python3)" || fail "Activate your build environment."
[[ "$("$py" -c 'import platform; print(platform.machine())')" == arm64 ]] || fail "Use an arm64 Python environment."
data="$PWD/blissDLX_data"
for file in gui.py icon.icns LICENSE "$data/assets/logo.png" "$data/yt-dlp" "$data/deno"; do
    [[ -s "$file" ]] || fail "Missing $file"
done
for tool in "$data/yt-dlp" "$data/deno"; do
    [[ -x "$tool" ]] || fail "$tool needs execute permission."
    lipo "$tool" -verify_arch arm64 || fail "$tool needs an arm64 slice."
done

#Stage the Mac notices separately so the Windows licence directory stays intact.
mkdir -p build/macos dist/macos
stage="$(mktemp -d "$PWD/build/macos/notices.XXXXXX")"
trap 'rm -rf "$stage"' EXIT
cp LICENSE "$stage/blissDLX-LICENSE.txt"
for file in Qt-GPLv3.txt Qt-LGPLv3.txt deno-LICENSE.txt yt-dlp-LICENSE.txt yt-dlp-THIRD-PARTY.txt; do
    cp "$data/licenses/$file" "$stage/"
done
"$py" - "$stage" <<'PY'
import importlib.metadata as metadata
import platform, shutil, sys, sysconfig
from pathlib import Path

out = Path(sys.argv[1])
license_file = Path(sysconfig.get_path("stdlib")) / "LICENSE.txt"
if not license_file.is_file():
    license_file = Path("blissDLX_data/licenses/Python-LICENSE.txt")
    print("Check the repository Python notice against Python", platform.python_version())
shutil.copyfile(license_file, out / "Python-LICENSE.txt")
lines = ["blissDLX for Apple Silicon", "https://github.com/xxatchintha/blissDLX",
         "Python " + platform.python_version(), "https://github.com/python/cpython",
         "Qt and PySide6: https://code.qt.io/", "https://github.com/numpy/numpy",
         "https://github.com/pyinstaller/pyinstaller",
         "FFmpeg and FFprobe are supplied by the user.", ""]
for name in ("numpy", "PySide6", "PySide6_Essentials", "PySide6_Addons",
             "PySide6_Pdf", "PySide6_WebEngine", "shiboken6", "certifi",
             "pyinstaller", "pyinstaller-hooks-contrib"):
    try:
        dist = metadata.distribution(name)
    except metadata.PackageNotFoundError:
        if name in ("numpy", "PySide6", "shiboken6", "pyinstaller"):
            raise
        continue
    lines.append(f"{name} {dist.version}")
    for f in dist.files or ():
        if ".." in f.parts or f.is_absolute() or not any(p.endswith(".dist-info") for p in f.parts):
            continue
        if not any(p.lower().startswith(("license","licence","copying","notice","authors")) for p in f.parts):
            continue
        target = out / f
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(dist.locate_file(f), target)
(out / "SOURCE_CODE.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
PY
yt_version="$("$data/yt-dlp" --ignore-config --version)"
deno_version="$("$data/deno" --version | sed -n "1p")"
printf 'yt-dlp %s\nhttps://github.com/yt-dlp/yt-dlp/releases/tag/%s\n%s\nhttps://github.com/denoland/deno\n' "$yt_version" "$yt_version" "$deno_version" >> "$stage/SOURCE_CODE.txt"

"$py" -m PyInstaller --name blissDLX --windowed --onedir \
    --icon "$PWD/icon.icns" --target-architecture arm64 \
    --specpath build/macos-spec --distpath dist/macos --workpath build/macos \
    --add-data "$data/assets:blissDLX_data/assets" \
    --add-data "$data/yt-dlp:blissDLX_data" \
    --add-data "$stage:blissDLX_data/licenses" \
    --add-binary "$data/deno:blissDLX_data" \
    --clean --noconfirm gui.py

app=dist/macos/blissDLX.app
zip=dist/macos/blissDLX-macOS-arm64-test.zip
for item in assets/logo.png yt-dlp deno licenses/SOURCE_CODE.txt licenses/blissDLX-LICENSE.txt; do
    [[ -s "$app/Contents/Frameworks/blissDLX_data/$item" ]] || fail "Missing bundled $item"
done
codesign --verify --deep --strict --verbose=2 "$app"
ditto -c -k --keepParent "$app" "$stage/test.zip"
unzip -tq "$stage/test.zip"
mv -f "$stage/test.zip" "$zip"
echo "Test archive: $zip"
echo "Local signature verified. This does not check notarization or Gatekeeper."
