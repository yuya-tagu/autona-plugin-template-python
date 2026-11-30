# SPDX-License-Identifier: MIT
# Copyright (c) 2026 taguyan
"""The template's worker: one job, ``hello``.

Autona starts it as ``worker.py describe`` (once, at install) and
``worker.py run <request.json>`` (per job). autona_plugin.py (the official
SDK, one file) does the protocol: events as JSON lines, the cancel, the exit
code. Replace ``hello`` with your own job and keep ``JOBS`` in step with the
``jobs`` of plugin.json.
"""

import autona_plugin as ap

STEPS = 5
STEP_SECONDS = 0.2


def greeting(name, locale):
    """The text the job writes (a pure function: easy to test)."""
    return f"こんにちは、{name}！" if locale == "ja" else f"Hello, {name}!"


def hello(request):
    name = str(request.params.get("name") or "world").strip() or "world"
    ap.stage("greet", {"ja": "あいさつ", "en": "Greeting"}, 1, 2)
    for step in range(STEPS):
        ap.check_cancel()  # raises Cancelled after the host's cancel: the SDK ends it 130
        ap.progress(fraction=step / STEPS, overall=step / STEPS / 2)
        ap.log({"ja": f"{step + 1}/{STEPS} 作業中", "en": f"Working {step + 1}/{STEPS}"})
        ap.wait_cancel(STEP_SECONDS)  # a sleep that wakes at the cancel
    ap.check_cancel()
    ap.stage("write", {"ja": "書き出し", "en": "Writing"}, 2, 2)
    text = greeting(name, request.locale)
    with open(request.out_path("hello.txt"), "w", encoding="utf-8") as file:
        file.write(text + "\n")
    ap.progress(fraction=1, overall=1)
    return ap.Done({"ja": f"あいさつを書きました: {name}", "en": f"Wrote a greeting for {name}"},
                   [ap.artifact("hello.txt", "text", {"ja": "あいさつ", "en": "Greeting"})])


JOBS = {"hello": hello}


if __name__ == "__main__":
    ap.main(JOBS)
