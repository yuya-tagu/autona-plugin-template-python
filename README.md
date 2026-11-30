# autona-plugin-template-python

A template for an [Autona](https://github.com/yuya-tagu/Autona) plugin written in Python. Python standard library only; shipped as a PyInstaller onedir exe.
Autona のプラグインを Python で書くための雛形です。標準ライブラリだけで動き、PyInstaller の onedir で exe にして配ります。

> **Do not publish with the id `example.hello`.** It is a placeholder: change `id` (and the names around it) before your first release, or Autona will treat your plugin as the sample.
> **`example.hello` のまま公開しないでください。** 雛形の仮の id です。最初のリリースの前に必ず自分の id に変えてください。

Requirements: Python 3.12 (3.8+ runs the worker), and `pip install pytest` for the tests; `pip install pyinstaller` only to build the exe.
前提: Python 3.12（ワーカーは 3.8 以上で動く）。テストは `pip install pytest`、exe を作るときだけ `pip install pyinstaller`。

The sample job `hello` takes a name, reports stage / progress / log, honours the cancel and writes a text artifact. The plugin id `example.hello` is a placeholder.

## English

1. **Use this template** on GitHub to make your own repository.
2. Replace the names:
   - `plugin.json`: `id` (`<author>.<name>`, lowercase; `taguyan.` is reserved), `name`, `author`, `description`, `permissions` (declare what you really use), `jobs`, and `update.github` (the placeholder `"you/your-repo"` becomes your own repository, so Autona can look for updates).
   - `build.py`: `EXE_NAME` (the exe's name, `bin/<EXE_NAME>.exe`) and `WORKER` if you rename `worker.py`.
   - `worker.py`: your job handlers and the `JOBS` table (keys = job ids in `plugin.json`).
   - `LICENSE`: add your own copyright line and keep the `taguyan` line (the template's). Optionally add `icon.png` (png, up to 256 KiB, `"icon": "icon.png"` in `plugin.json`).
3. **Try it as a development folder.** In Autona, turn on the developer option in the Plugins page and add this folder. `entry` is `["python", "worker.py"]`, so Autona runs the source directly; no build needed. (This development entry, with its arguments, is dropped from the release: `build.py` writes `["bin/<EXE_NAME>.exe"]`.)
4. **Fake host** (no Autona needed):
   ```
   python autona_plugin.py check --dev .
   python autona_plugin.py run . hello
   ```
   Options: `--params p.json` (a JSON file such as `{"name": "Autona"}`), `--setting K=V`, `--input K=PATH`, `--cancel-after N`. `python -m pytest` runs the tests (the worker through the fake host, and the packaging).
5. **Release.** Set `version` in `plugin.json`, commit, then push a tag `v<version>` (e.g. `git tag v0.1.0 && git push origin v0.1.0`). The workflow builds with PyInstaller, runs `check` on the source and the staged folder, and publishes a release with the zip and `autona-plugin.json`. Locally: `pip install pyinstaller` then `python build.py --check`.
6. **Listing.** To get listed in Autona's plugin page, follow [docs/plugins/README.md](https://github.com/yuya-tagu/Autona/blob/main/docs/plugins/README.md) (the release must have `autona-plugin.json` and the zip, and the repository a LICENSE).

Rules to keep: never build with `--noconsole` (the worker writes events to stdout); the zip holds one `<id>/` folder with `/` separators and ASCII names (`build.py` does this); do not put secrets in events or logs.

## 日本語

1. GitHub の **Use this template** で自分のリポジトリを作ります。
2. 名前を置き換えます。
   - `plugin.json`: `id`（`作者.名前`・小文字。`taguyan.` は予約）・`name`・`author`・`description`・`permissions`（実際に使う物だけ）・`jobs`・`update.github`（仮の `"you/your-repo"` を自分のリポジトリに置き換えます。更新の確認に使います）。
   - `build.py`: `EXE_NAME`（`bin/<EXE_NAME>.exe`）。`worker.py` を改名したら `WORKER` も。
   - `worker.py`: ジョブの処理と `JOBS`（キーは `plugin.json` のジョブ id）。
   - `LICENSE`: 自分の著作権の行を足し、雛形の `taguyan` の行は残します。`icon.png` は任意（png・256 KiB まで・`plugin.json` に `"icon": "icon.png"`）。
3. **開発中のフォルダとして試す**: Autona のプラグインのページで開発者向けの設定を有効にし、このフォルダを追加します。`entry` が `["python", "worker.py"]` なのでソースがそのまま走り、ビルドは要りません（この開発用の entry は引数ごと配布では捨てられ、`build.py` が `["bin/<EXE_NAME>.exe"]` を書きます）。
4. **偽ホスト**（Autona 無しで確かめる）: `python autona_plugin.py check --dev .` と `python autona_plugin.py run . hello`（`--params p.json` は `{"name": "Autona"}` のような JSON ファイル）。`python -m pytest` でテスト（偽ホスト経由のワーカーと、パッケージング）。
5. **リリース**: `plugin.json` の `version` を決めてコミットし、タグ `v<version>` を push します。CI が PyInstaller で exe を作り、`check` を通し、zip と `autona-plugin.json` を付けたリリースを作ります。手元では `pip install pyinstaller` のあと `python build.py --check`。
6. **掲載の申請**: [docs/plugins/README.md](https://github.com/yuya-tagu/Autona/blob/main/docs/plugins/README.md) に従います（リリースに `autona-plugin.json` と zip、リポジトリに LICENSE が必要）。

守ること: `--noconsole` を付けない（stdout にイベントを書く）。zip は `<id>/` 1 フォルダ・`/` 区切り・ASCII 名（`build.py` が作ります）。イベントやログに秘密を出さない。

## License

MIT. `autona_plugin.py` is Autona's official SDK (MIT), copied here unchanged.
