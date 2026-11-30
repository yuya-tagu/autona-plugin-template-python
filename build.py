# SPDX-License-Identifier: MIT
# Copyright (c) 2026 taguyan
"""Build the plugin's exe and the files a release holds.

    python build.py                    # bin/, dist/<id>/, the zip, autona-plugin.json
    python build.py --check            # then the SDK's fake-host checks (dev and staged)
    python build.py --tag v1.2.3       # the tag written to autona-plugin.json (default v<version>)

1. PyInstaller onedir (``--onedir``; never --noconsole: the worker writes its
   events to stdout) into build/, copied to bin/. bin/<EXE_NAME>.exe is the
   entry of the staged plugin.json.
2. dist/<id>/ gets plugin.json (its entry rewritten to bin/<EXE_NAME>.exe),
   LICENSE, icon.png (when there is one) and bin/: the folder Autona installs
   as plugins/<id>/.
3. dist/<id>-<version>-windows-x64.zip holds that folder as its one top
   folder (``/`` separators, ASCII names; made with zipfile, never
   Compress-Archive).
4. dist/autona-plugin.json: the release descriptor Autona reads (ADR-009 C.1).

bin/, build/ and dist/ are not committed. Replace EXE_NAME and WORKER with
yours; everything else reads plugin.json.
"""

import argparse
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

EXE_NAME = "hello"
WORKER = "worker.py"
PLATFORM = "windows-x64"
OPTIONAL_FILES = ("icon.png",)
REQUIRED_FILES = ("LICENSE",)

ROOT = os.path.dirname(os.path.abspath(__file__))


def skipped(name):
    """What a release never holds (the SDK's check skips the same): dot names, caches."""
    return name.startswith(".") or name == "__pycache__"


def read_manifest(root=ROOT):
    with open(os.path.join(root, "plugin.json"), encoding="utf-8-sig") as file:
        return json.load(file)


def build_exe(root=ROOT):
    work = os.path.join(root, "build", "pyinstaller")
    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--onedir", "--name", EXE_NAME, "--noconfirm",
         "--clean", "--distpath", os.path.join(work, "dist"),
         "--workpath", os.path.join(work, "work"), "--specpath", work,
         os.path.join(root, WORKER)],
        cwd=root, check=True)
    bin_dir = os.path.join(root, "bin")
    shutil.rmtree(bin_dir, ignore_errors=True)
    shutil.copytree(os.path.join(work, "dist", EXE_NAME), bin_dir)
    print(f"built {os.path.join(bin_dir, EXE_NAME + '.exe')}")


def staged_manifest(manifest):
    """The manifest a release holds: only entry changes (the dev one runs the source)."""
    staged = dict(manifest)
    staged["entry"] = [f"bin/{EXE_NAME}.exe"]
    return staged


def stage(root=ROOT):
    """dist/<id>/ from plugin.json, LICENSE, icon.png (if any) and bin/. Returns its path."""
    manifest = read_manifest(root)
    target = os.path.join(root, "dist", manifest["id"])
    shutil.rmtree(target, ignore_errors=True)
    os.makedirs(target)
    with open(os.path.join(target, "plugin.json"), "w", encoding="utf-8", newline="\n") as file:
        json.dump(staged_manifest(manifest), file, ensure_ascii=False, indent=2)
        file.write("\n")
    for name in REQUIRED_FILES:
        shutil.copy2(os.path.join(root, name), os.path.join(target, name))
    for name in OPTIONAL_FILES:
        if os.path.isfile(os.path.join(root, name)):
            shutil.copy2(os.path.join(root, name), os.path.join(target, name))
    shutil.copytree(os.path.join(root, "bin"), os.path.join(target, "bin"),
                    ignore=lambda _folder, names: [n for n in names if skipped(n)])
    print(f"staged {target}")
    return target


def zip_name(manifest):
    return f"{manifest['id']}-{manifest['version']}-{PLATFORM}.zip"


def make_zip(staged, manifest, out_dir):
    """The zip of the staged folder: one top folder <id>/, '/' separators, sorted."""
    path = os.path.join(out_dir, zip_name(manifest))
    top = manifest["id"]
    names = []
    for folder, dirs, files in os.walk(staged):
        dirs[:] = [d for d in dirs if not skipped(d)]
        for name in (n for n in files if not skipped(n)):
            full = os.path.join(folder, name)
            names.append((top + "/" + os.path.relpath(full, staged).replace(os.sep, "/"), full))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for arcname, full in sorted(names):
            archive.write(full, arcname)
    return path


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def descriptor(manifest, zip_path, tag=None):
    """autona-plugin.json (ADR-009 C.1)."""
    return {
        "autona_plugin": 1,
        "id": manifest["id"],
        "version": manifest["version"],
        "tag": tag or f"v{manifest['version']}",
        "protocol": manifest["protocol"],
        "min_autona": manifest["min_autona"],
        "zip": {"name": os.path.basename(zip_path), "size": os.path.getsize(zip_path),
                "sha256": sha256_of(zip_path)},
    }


def package(root=ROOT, tag=None):
    """stage -> zip -> autona-plugin.json (bin/ must exist). Returns (staged, zip, descriptor path)."""
    manifest = read_manifest(root)
    dist = os.path.join(root, "dist")
    for old in glob.glob(os.path.join(dist, "*.zip")):  # a release holds one zip
        os.remove(old)
    staged = stage(root)
    zip_path = make_zip(staged, manifest, dist)
    descriptor_path = os.path.join(dist, "autona-plugin.json")
    with open(descriptor_path, "w", encoding="utf-8", newline="\n") as file:
        json.dump(descriptor(manifest, zip_path, tag), file, indent=2)
        file.write("\n")
    print(f"wrote {zip_path}\nwrote {descriptor_path}")
    return staged, zip_path, descriptor_path


def check(staged, root=ROOT):
    """The SDK's fake host on the source folder (dev) and on the staged folder."""
    sdk = os.path.join(root, "autona_plugin.py")
    ok = True
    for args in (["--dev", root], [staged]):
        ok = subprocess.run([sys.executable, sdk, "check", *args], cwd=root).returncode == 0 and ok
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="run the fake host's checks after")
    parser.add_argument("--tag", help="the release tag (default v<version>)")
    args = parser.parse_args()
    build_exe()
    staged, _, _ = package(tag=args.tag)
    if args.check and not check(staged):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
