"""build.py's packaging (no PyInstaller: a fake bin/ stands in for it)."""

import hashlib
import json
import os
import shutil
import zipfile

import pytest

import build

MANIFEST = build.read_manifest()


@pytest.fixture
def project(tmp_path):
    """A copy of the repo's plugin files with a fake bin/."""
    for name in ("plugin.json", "LICENSE"):
        shutil.copy2(os.path.join(build.ROOT, name), tmp_path / name)
    exe = tmp_path / "bin" / f"{build.EXE_NAME}.exe"
    exe.parent.mkdir()
    exe.write_bytes(b"MZ fake")
    (tmp_path / "bin" / "_internal").mkdir()
    (tmp_path / "bin" / "_internal" / "base_library.zip").write_bytes(b"PK fake")
    return tmp_path


def test_entry_is_rewritten_and_the_rest_is_kept():
    staged = build.staged_manifest(MANIFEST)
    assert staged["entry"] == [f"bin/{build.EXE_NAME}.exe"]
    assert {k: v for k, v in staged.items() if k != "entry"} == \
           {k: v for k, v in MANIFEST.items() if k != "entry"}
    assert MANIFEST["entry"] == ["python", "worker.py"]


def test_stage_holds_the_release_folder(project):
    staged = build.stage(str(project))
    assert os.path.basename(staged) == MANIFEST["id"]
    with open(os.path.join(staged, "plugin.json"), encoding="utf-8") as file:
        assert json.load(file)["entry"] == [f"bin/{build.EXE_NAME}.exe"]
    assert os.path.isfile(os.path.join(staged, "LICENSE"))
    assert os.path.isfile(os.path.join(staged, "bin", f"{build.EXE_NAME}.exe"))
    assert not os.path.exists(os.path.join(staged, "icon.png"))  # optional: absent here


def test_icon_is_copied_when_there_is_one(project):
    (project / "icon.png").write_bytes(b"\x89PNG")
    staged = build.stage(str(project))
    assert os.path.isfile(os.path.join(staged, "icon.png"))


def test_zip_has_one_top_folder_with_slashes_and_ascii_names(project):
    _, zip_path, _ = build.package(str(project))
    assert os.path.basename(zip_path) == f"{MANIFEST['id']}-{MANIFEST['version']}-windows-x64.zip"
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
    assert names and all(name.startswith(MANIFEST["id"] + "/") for name in names)
    assert all("\\" not in name and name.isascii() for name in names)
    assert f"{MANIFEST['id']}/plugin.json" in names
    assert f"{MANIFEST['id']}/bin/{build.EXE_NAME}.exe" in names
    assert f"{MANIFEST['id']}/bin/_internal/base_library.zip" in names
    assert len(names) == len(set(names))


def test_descriptor_matches_the_zip(project):
    _, zip_path, descriptor_path = build.package(str(project), tag="v9.9.9")
    with open(descriptor_path, encoding="utf-8") as file:
        data = json.load(file)
    with open(zip_path, "rb") as file:
        digest = hashlib.sha256(file.read()).hexdigest()
    assert data == {
        "autona_plugin": 1, "id": MANIFEST["id"], "version": MANIFEST["version"],
        "tag": "v9.9.9", "protocol": [1], "min_autona": MANIFEST["min_autona"],
        "zip": {"name": os.path.basename(zip_path), "size": os.path.getsize(zip_path),
                "sha256": digest},
    }


def test_the_default_tag_is_v_version(project):
    _, _, descriptor_path = build.package(str(project))
    with open(descriptor_path, encoding="utf-8") as file:
        assert json.load(file)["tag"] == f"v{MANIFEST['version']}"
