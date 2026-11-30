"""The worker as a process, through the SDK's fake host (autona_plugin.py):
request.json, the environment, the job object, Autona's end table."""

import json
import os
import sys

import autona_plugin as ap
from conftest import ROOT


def environ():
    env = dict(os.environ)
    key = next((name for name in env if name.upper() == "PATH"), "PATH")
    env[key] = os.path.dirname(sys.executable) + os.pathsep + env.get(key, "")
    return env


def run(tmp_path, **options):
    events = []
    result = ap.fake_run(ROOT, "hello", work=str(tmp_path / "work"), environ=environ(),
                         on_event=events.append, **options)
    return result, events


def test_check_dev_passes():
    report = ap.check_folder(ROOT, dev=True, environ=environ())
    assert report["ok"], report
    assert report["describe"]["answer"]["id"] == "example.hello"


def test_hello_writes_the_greeting(tmp_path):
    result, events = run(tmp_path, params={"name": "Autona"}, locale="en")
    assert (result.state, result.exit_code) == ("done", 0), result.as_dict()
    assert result.rejected == []
    assert [a["path"] for a in result.final["artifacts"]] == ["hello.txt"]
    with open(os.path.join(result.folder, "out", "hello.txt"), encoding="utf-8") as file:
        assert file.read() == "Hello, Autona!\n"
    kinds = {event["type"] for event in events}
    assert {"stage", "progress", "log", "done"} <= kinds


def test_the_greeting_follows_the_locale(tmp_path):
    result, _ = run(tmp_path, params={"name": "太郎"}, locale="ja")
    with open(os.path.join(result.folder, "out", "hello.txt"), encoding="utf-8") as file:
        assert file.read() == "こんにちは、太郎！\n"


def test_a_cancel_ends_cancelled(tmp_path):
    result, _ = run(tmp_path, cancel_after=0.4)
    assert (result.state, result.exit_code) == ("cancelled", 130), result.as_dict()


def test_request_json_is_what_the_job_asked_for(tmp_path):
    result, _ = run(tmp_path)
    with open(os.path.join(result.folder, "request.json"), encoding="utf-8") as file:
        request = json.load(file)
    assert request["job"] == "hello" and request["protocol"] == 1
