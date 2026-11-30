# AGENTS.md

Rules and layout for **photovar**. Follow them when adding, moving or running code.

## Layout

```
photovar/
├── AGENTS.md               # these rules
├── README.md
├── requirements.txt        # pinned Python dependencies (single source of truth)
├── bin/                    # entry points; the only scripts users and agents call
│   ├── photovar            # launcher: creates .venv if needed, then runs src/starter.py
│   ├── fetch-extern        # downloads external programs listed in extern/programs.txt
│   └── extern              # runs a downloaded external program from extern/
├── src/                    # ALL Python source code
│   ├── starter.py          # bootstrap: verifies requirements, then calls main.py
│   ├── main.py             # the main program: creates QApplication + MainWindow
│   └── window.py           # Qt6 widgets: MainWindow, FileTable, check_icon()
├── extern/                 # downloaded external programs (not version controlled)
│   └── programs.txt        # manifest: name|url|executable
└── .venv/                  # virtual environment, created on demand (not version controlled)
```

## Rules

1. **All Python sources live in `src/`.** No `.py` files at the repository root, in
   `bin/` or in `extern/`.
2. **`bin/` holds the entry points.** `bin/photovar` is how the program is started;
   it is the only supported way to run the project. Keep it thin: no project logic.
3. **The virtual environment lives in `.venv/` inside the repository** and is never
   committed. `bin/photovar` creates it with `python3 -m venv` when it is missing,
   reinstalls the pinned modules when `requirements.txt` changes, and then runs the
   interpreter from `.venv/`. Code must never be run with the system Python and
   nothing may be installed globally.
4. **Every third-party module is pinned with `==` in `requirements.txt`** using the
   exact name and version. Unpinned or range requirements are rejected by the
   starter program. `requirements.txt` may stay empty (comments only) while the
   project uses the standard library alone.
5. **`src/starter.py` checks, `src/main.py` works.** The starter verifies that every
   entry in `requirements.txt` is installed in the running interpreter with the
   pinned version and aborts with a readable message otherwise. It then imports
   `main` from `src/` and calls `main(argv) -> int`. `src/main.py` must expose
   `main(argv: list[str] | None = None) -> int`, must not check requirements itself,
   and must not call `sys.exit()` from inside the function (return the exit code).
6. **`src/` is not a package.** The starter adds `src/` to `sys.path`, so modules in
   `src/` are imported by their plain name (`import main`, `from images import ...`).
   Do not add `src/__init__.py` and do not use `src.` prefixed imports.
7. **External programs are downloaded, not committed.** Each one is a line in
   `extern/programs.txt`:

   ```
   name|download-url|path/to/executable/inside/extern/name
   ```

   Install with `./bin/fetch-extern [name]` (no argument installs everything) and run
   with `./bin/extern <name> [args...]`. Python code that needs an external program
   resolves it under `PROJECT_ROOT / "extern" / <name>` and fails with a message
   telling the user to run `./bin/fetch-extern`, never by shelling out to a
   system-wide install.
8. **New dependency ⇒ two edits:** add the pinned line to `requirements.txt` and
   describe it here if it changes the layout or workflow. New external program ⇒
   add a manifest line to `extern/programs.txt` and run `./bin/fetch-extern`.
9. **`.gitignore` keeps `.venv/` and the downloaded contents of `extern/` out of
   version control.** `extern/programs.txt` stays tracked.
10. **The GUI is PyQt6.** `src/main.py` only creates the `QApplication`, shows
    `MainWindow` from `src/window.py` and returns `app.exec()`. Keep widgets and
    their layout in `src/window.py`; add new panels as widgets there (or as their
    own module in `src/` when they grow). Use `self.statusBar().showMessage(...)`
    for user feedback, and draw icons in code (`check_icon()`) instead of adding
    binary image assets. The menu bar is non-native (`setNativeMenuBar(False)`) so
    the menus stay visible inside the window on macOS too. PyQt6 is pinned in
    `requirements.txt`; do not use PySide.
11. Support **Python 3.9+**; keep `from __future__ import annotations` in modules
    that use modern type syntax. Format with 4-space indentation, double quotes and
    type hints on public functions.

## Running

```bash
./bin/photovar                   # creates/updates .venv, checks modules, opens the GUI
./bin/photovar --help            # Qt/argument help
./bin/photovar --version
./bin/fetch-extern               # download all external programs into extern/
./bin/extern <name> --version    # call a downloaded external program
```

`bin/photovar` re-installs `requirements.txt` only when the file's content hash
changed (stamp: `.venv/.requirements.sha256`). To repair a broken environment,
remove `.venv/` and start `./bin/photovar` again.

## Adding a dependency

1. Choose an exact version and add `package==x.y.z` to `requirements.txt`.
2. Run `./bin/photovar` — the launcher notices the change, installs it into `.venv/`
   and the starter verifies it before the main program starts.
3. Import it normally from `src/` code.

## Adding an external program

1. Add `name|https://example.org/tool.tar.gz|bin/tool` to `extern/programs.txt`.
   The third field is the executable's path relative to `extern/<name>/` (archives
   are unpacked there, so include any top-level directory they ship with).
2. Run `./bin/fetch-extern name` and check `./bin/extern name --version`.
3. Call it from Python through the path described in rule 7.

## Checks before finishing work

- `bash -n bin/photovar bin/fetch-extern bin/extern` for shell syntax.
- `./bin/photovar --help` as the smoke test (proves venv creation, install and the
  requirement check run end to end).
