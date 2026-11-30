# autona-plugin-template-python

A template for an [Autona](https://github.com/yuya-tagu/Autona) plugin written in Python. Python standard library only; shipped as a PyInstaller onedir exe.
Autona のプラグインを Python で書くための雛形です。標準ライブラリだけで動き、PyInstaller の onedir で exe にして配ります。

The sample job `hello` takes a name, reports stage / progress / log, honours the cancel and writes a text artifact. The plugin id `example.hello` is a placeholder.

## English

1. **Use this template** on GitHub to make your own repository.
2. Replace the names:
   - `plugin.json`: `id` (`<author>.<name>`, lowercase; `taguyan.` is reserved), `name`, `author`, `description`, `permissions` (declare what you really use), `jobs`, and `update.github` (`"you/your-repo"`, so Autona can look for updates).
   - `build.py`: `EXE_NAME` (the exe's name, `bin/<EXE_NAME>.exe`) and `WORKER` if you rename `worker.py`.
   - `worker.py`: your job handlers and the `JOBS` table (keys = job ids in `plugin.json`).
   - `LICENSE` (your name). Optionally add `icon.png` (png, up to 256 KiB, `"icon": "icon.png"` in `plugin.json`).
3. **Try it as a development folder.** In Autona, turn on the developer option in the Plugins page and add this folder. `entry` is `["python", "worker.py"]`, so Autona runs the source directly; no build needed.
4. **Fake host** (no Autona needed):
   ```
   python autona_plugin.py check --dev .
   python autona_plugin.py run . hello
   ```
   `run` is `python autona_plugin.py run . hello [--params p.json] [--setting K=V] [--input K=PATH] [--cancel-after N]`. `python -m pytest` runs the tests (the worker through the fake host, and the packaging).
5. **Release.** Set `version` in `plugin.json`, commit, then push a tag `v<version>` (e.g. `git tag v0.1.0 && git push origin v0.1.0`). The workflow builds with PyInstaller, runs `check` on the source and the staged folder, and publishes a release with the zip and `autona-plugin.json`. Locally: `pip install pyinstaller` then `python build.py --check`.
6. **Listing.** To get listed in Autona's plugin page, follow [docs/plugins/README.md](https://github.com/yuya-tagu/Autona/blob/main/docs/plugins/README.md) (the release must have `autona-plugin.json` and the zip, and the repository a LICENSE).

Rules to keep: never build with `--noconsole` (the worker writes events to stdout); the zip holds one `<id>/` folder with `/` separators and ASCII names (`build.py` does this); do not put secrets in events or logs.

## 日本語

1. GitHub の **Use this template** で自分のリポジトリを作ります。
2. 名前を置き換えます。
   - `plugin.json`: `id`（`作者.名前`・小文字。`taguyan.` は予約）・`name`・`author`・`description`・`permissions`（実際に使う物だけ）・`jobs`・`update.github`（`"あなた/リポジトリ"`。更新の確認に使います）。
   - `build.py`: `EXE_NAME`（`bin/<EXE_NAME>.exe`）。`worker.py` を改名したら `WORKER` も。
   - `worker.py`: ジョブの処理と `JOBS`（キーは `plugin.json` のジョブ id）。
   - `LICENSE`（名前）。`icon.png` は任意（png・256 KiB まで・`plugin.json` に `"icon": "icon.png"`）。
3. **開発中のフォルダとして試す**: Autona のプラグインのページで開発者向けの設定を有効にし、このフォルダを追加します。`entry` が `["python", "worker.py"]` なのでソースがそのまま走り、ビルドは要りません。
4. **偽ホスト**（Autona 無しで確かめる）: `python autona_plugin.py check --dev .` と `python autona_plugin.py run . hello --params p.json`。`python -m pytest` でテスト（偽ホスト経由のワーカーと、パッケージング）。
5. **リリース**: `plugin.json` の `version` を決めてコミットし、タグ `v<version>` を push します。CI が PyInstaller で exe を作り、`check` を通し、zip と `autona-plugin.json` を付けたリリースを作ります。手元では `pip install pyinstaller` のあと `python build.py --check`。
6. **掲載の申請**: [docs/plugins/README.md](https://github.com/yuya-tagu/Autona/blob/main/docs/plugins/README.md) に従います（リリースに `autona-plugin.json` と zip、リポジトリに LICENSE が必要）。

守ること: `--noconsole` を付けない（stdout にイベントを書く）。zip は `<id>/` 1 フォルダ・`/` 区切り・ASCII 名（`build.py` が作ります）。イベントやログに秘密を出さない。

## License

MIT. `autona_plugin.py` is Autona's official SDK (MIT), copied here unchanged.
