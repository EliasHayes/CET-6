"""Build the CET-6 Listening APK with the raw Android build tools (no Gradle).

Prerequisites (portable, no system install needed):
  ANDROID_SDK_ROOT  -> contains build-tools/34.0.0 and platforms/android-34
  JAVA_HOME         -> JDK 17

Steps: aapt2 compile -> aapt2 link (+assets, +R.java) -> javac -> d8
       -> zip dex into apk -> zipalign -> apksigner (debug key, auto-generated).

Usage:
  python android/build_apk.py
"""
from __future__ import annotations

import os
import pathlib
import re
import shutil
import subprocess
import sys
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent                     # CET6-Listening/
APP = HERE / "app"
OUT = HERE / "out"
ASSETS = OUT / "assets"

SDK = pathlib.Path(os.environ.get("ANDROID_SDK_ROOT") or os.environ.get("ANDROID_HOME") or "")
JDK = pathlib.Path(os.environ.get("JAVA_HOME") or "")
BT = SDK / "build-tools" / "34.0.0"
ANDROID_JAR = SDK / "platforms" / "android-34" / "android.jar"

KEYSTORE = HERE / "debug.keystore"
KS_PASS = "android"
KS_ALIAS = "androiddebugkey"

# mp3 / pdf are already compressed; store them to keep the apk fast to read
STORED_SUFFIXES = {".mp3", ".pdf", ".png"}


def run(cmd, **kw):
    print("$", " ".join(str(c) for c in cmd)[:300])
    env = dict(os.environ)
    if JDK:
        env["JAVA_HOME"] = str(JDK)
        env["PATH"] = str(JDK / "bin") + os.pathsep + env.get("PATH", "")
    r = subprocess.run(
        [str(c) for c in cmd],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        **kw,
    )
    out = (r.stdout or "").strip()
    err = (r.stderr or "").strip()
    if out:
        print(out[:4000])
    if r.returncode != 0:
        if err:
            print(err[:4000], file=sys.stderr)
        raise SystemExit(f"FAILED ({r.returncode})")
    return r


def check_toolchain() -> None:
    missing = [p for p in (BT / "aapt2.exe", ANDROID_JAR, JDK / "bin" / "javac.exe") if not p.exists()]
    if missing:
        print("Missing toolchain files:", *[str(m) for m in missing], sep="\n  ", file=sys.stderr)
        print("\nSet ANDROID_SDK_ROOT (build-tools 34.0.0 + platforms/android-34) and JAVA_HOME (JDK 17).",
              file=sys.stderr)
        raise SystemExit(2)


def collect_assets() -> None:
    """Copy index.html + bundle.js + every audio/pdf referenced by the bundle.

    Assets are overwritten in place rather than deleting the tree first so the
    build stays incremental (a full rebuild copies ~120 files anyway).
    """
    (ASSETS / "data").mkdir(parents=True, exist_ok=True)
    (ASSETS / "audio").mkdir(parents=True, exist_ok=True)
    (ASSETS / "papers").mkdir(parents=True, exist_ok=True)

    shutil.copy2(ROOT / "index.html", ASSETS / "index.html")
    shutil.copy2(ROOT / "data" / "bundle.js", ASSETS / "data" / "bundle.js")

    bundle = (ROOT / "data" / "bundle.js").read_text(encoding="utf-8")
    refs = sorted(set(re.findall(r'"audio":"([^"]+)"', bundle)))
    refs += sorted(set(re.findall(r'"(?:pdf|ansPdf)":"([^"]+)"', bundle)))
    for rel in refs:
        src = ROOT / rel
        if not src.exists():
            print(f"[!] missing asset: {rel}")
            continue
        dst = ASSETS / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    total = sum(f.stat().st_size for f in ASSETS.rglob("*") if f.is_file())
    print(f"[assets] {len(refs) + 2} files, {total / 1048576:.1f} MB")


def build_unsigned(base_apk: pathlib.Path, dex: pathlib.Path, target: pathlib.Path) -> None:
    """Merge aapt2 output + assets + classes.dex into one zip.

    aapt2 on Windows writes asset entries with backslash separators, which breaks
    zip readers, so assets are injected here instead of via `aapt2 link -A`.
    Media files are STORED (already compressed); base entries keep their method.
    """
    with zipfile.ZipFile(base_apk) as zin, zipfile.ZipFile(target, "w") as zout:
        for item in zin.infolist():
            zout.writestr(
                zipfile.ZipInfo(item.filename, date_time=item.date_time),
                zin.read(item.filename),
                compress_type=item.compress_type,
            )
        zout.write(dex, "classes.dex", compress_type=zipfile.ZIP_DEFLATED)
        for path in sorted(ASSETS.rglob("*")):
            if not path.is_file():
                continue
            arc = "assets/" + path.relative_to(ASSETS).as_posix()
            method = (zipfile.ZIP_STORED
                      if path.suffix.lower() in STORED_SUFFIXES
                      else zipfile.ZIP_DEFLATED)
            zout.write(path, arc, compress_type=method)


def main() -> int:
    check_toolchain()
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ("res.zip", "base.apk", "unsigned.apk", "aligned.apk", "CET6-Listening.apk", "classes.dex"):
        (OUT / name).unlink(missing_ok=True)
    for sub in ("gen", "classes"):
        if (OUT / sub).exists():
            shutil.rmtree(OUT / sub)
    collect_assets()

    run([BT / "aapt2.exe", "compile", "--dir", APP / "res", "-o", OUT / "res.zip"])

    run([
        BT / "aapt2.exe", "link",
        "-I", ANDROID_JAR,
        "--manifest", APP / "AndroidManifest.xml",
        "--java", OUT / "gen",
        "--min-sdk-version", "21",
        "--target-sdk-version", "34",
        "--version-code", "5",
        "--version-name", "1.0.5",
        "-o", OUT / "base.apk",
        OUT / "res.zip",
    ])

    classes = OUT / "classes"
    classes.mkdir()
    srcs = list((APP / "src").rglob("*.java")) + list((OUT / "gen").rglob("*.java"))
    run([
        JDK / "bin" / "javac.exe",
        "-encoding", "UTF-8",
        "-source", "8", "-target", "8",
        "-bootclasspath", ANDROID_JAR,
        "-classpath", ANDROID_JAR,
        "-d", classes,
        *srcs,
    ])

    run([
        BT / "d8.bat",
        "--min-api", "21",
        "--lib", ANDROID_JAR,
        "--output", OUT,
        *[str(p) for p in classes.rglob("*.class")],
    ])

    unsigned = OUT / "unsigned.apk"
    build_unsigned(OUT / "base.apk", OUT / "classes.dex", unsigned)

    aligned = OUT / "aligned.apk"
    run([BT / "zipalign.exe", "-p", "-f", "4", unsigned, aligned])

    if not KEYSTORE.exists():
        run([
            JDK / "bin" / "keytool.exe", "-genkeypair", "-v",
            "-keystore", KEYSTORE, "-storepass", KS_PASS, "-keypass", KS_PASS,
            "-alias", KS_ALIAS, "-keyalg", "RSA", "-keysize", "2048",
            "-validity", "10000",
            "-dname", "CN=Android Debug,O=Android,C=US",
        ])

    final = OUT / "CET6-Listening.apk"
    run([
        BT / "apksigner.bat", "sign",
        "--ks", KEYSTORE, "--ks-pass", f"pass:{KS_PASS}",
        "--key-pass", f"pass:{KS_PASS}",
        "--ks-key-alias", KS_ALIAS,
        "--v1-signing-enabled", "true",
        "--v2-signing-enabled", "true",
        "--v3-signing-enabled", "true",
        "--out", final, aligned,
    ])
    run([BT / "apksigner.bat", "verify", "--print-certs", final])

    print(f"\n[ok] APK -> {final}  ({final.stat().st_size / 1048576:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
