# 🤖 FileBot — File Organizer Bot

> An entry-level Python automation bot that sorts messy folders into clean subfolders by file type. **No API key. No dependencies. Just Python.**

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![No API Key](https://img.shields.io/badge/API%20Key-Not%20Required-brightgreen)

---

## What it does

Point FileBot at any folder — your Downloads, Desktop, or anywhere — and it will:

1. **Scan** all files and identify their type by extension
2. **Preview** exactly what will move where (dry run)
3. **Sort** files into named subfolders: `Images/`, `Documents/`, `Code/`, etc.
4. **Log** every action to `filebot.log`
5. **Undo** — move everything back to the root folder if you change your mind

All from a clean interactive terminal menu.

---

## Demo

```
  🤖  FILEBOT — File Organizer Bot

  MAIN MENU
  [1]  Sort a folder       — move files into subfolders by type
  [2]  Dry run             — preview what would happen, no changes made
  [3]  Scan & summarise    — see a breakdown of files in a folder
  [4]  Undo last sort      — move files back to the root folder
  [5]  View log            — see recent activity
  [6]  Show file rules     — see which extensions go where
  [q]  Quit

  Preview — 24 file(s) will be sorted:

  🖼   Images          6 file(s)
       photo1.jpg
       screenshot.png
       … and 4 more
  📄  Documents        3 file(s)
  💻  Code             9 file(s)
  🗜   Archives         2 file(s)
  📦  Misc             4 file(s)

  DONE
  Moved    24
  Log  →  filebot.log
```

---

## Quickstart

**1. Clone the repo**

```bash
git clone https://github.com/your-username/filebot.git
cd filebot
```

**2. Run it — no install needed**

```bash
python filebot.py
```

FileBot uses only Python standard library modules (`os`, `shutil`, `pathlib`, `logging`). Nothing to install.

---

## Requirements

- Python 3.8 or higher
- No packages, no API keys, no accounts

---

## Folder categories

| Category | Extensions |
|---|---|
| Images | jpg, jpeg, png, gif, bmp, svg, webp, heic, raw … |
| Videos | mp4, mov, avi, mkv, wmv, flv, webm … |
| Audio | mp3, wav, flac, aac, ogg, m4a … |
| Documents | pdf, doc, docx, txt, md, epub … |
| Spreadsheets | xls, xlsx, csv, ods … |
| Presentations | ppt, pptx, key … |
| Archives | zip, rar, tar, gz, 7z, dmg, iso … |
| Code | py, js, ts, html, css, java, go, rs, sh … |
| Executables | exe, msi, deb, apk … |
| Fonts | ttf, otf, woff, woff2 … |
| Design | psd, ai, fig, blend, stl … |
| Misc | anything not matched above |

---

## Menu options

**Sort a folder** — moves files into subfolders. Asks for confirmation first.

**Dry run** — shows exactly what would happen without moving a single file. Always start here.

**Scan & summarise** — shows a bar chart breakdown of file types in a folder.

**Undo last sort** — moves all files from category subfolders back to the root. Removes the empty subdirs afterwards.

**View log** — shows the last 30 entries from `filebot.log`.

**Show file rules** — lists every extension and its destination folder.

---

## Conflict handling

When a file with the same name already exists at the destination, you can choose:

- **Rename** — adds a number suffix: `photo_1.jpg`, `photo_2.jpg` *(default)*
- **Skip** — leaves the original in place
- **Overwrite** — replaces the destination file

---

## Customising file rules

Open `filebot.py` and edit the `FILE_RULES` dictionary at the top:

```python
FILE_RULES = {
    "Images": [".jpg", ".jpeg", ".png", ...],
    "Work":   [".pdf", ".docx"],        # add a custom category
    ...
}
```

Add new categories, change which extensions go where, or remove categories you don't need. No other changes required.

---

## Project structure

```
filebot/
├── filebot.py    ← the bot (run this)
├── filebot.log   ← auto-created on first run
└── README.md
```

---

## Running in VS Code

1. Open the folder in VS Code
2. Open terminal: Ctrl+backtick
3. `python filebot.py`

## Running in PyCharm

1. Open `filebot.py`
2. Press `Shift+F10` or click the green ▶ Run button

---

## Safety notes

- FileBot only touches files **directly inside** the folder you choose — it won't recurse into subfolders
- It will never delete files — only move them
- The **Undo** option lets you reverse a sort at any time
- Always use **Dry Run** first on important folders

---

## Contributing

Ideas for extension:
- `--path` CLI argument to skip the menu
- Scheduled mode (run on a timer with `schedule`)
- Config file to save your preferred folder and rules
- Duplicate file detection

---

## License

MIT — free to use, modify, and share.
