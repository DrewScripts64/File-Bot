#!/usr/bin/env python3
"""
FileBot — Entry-level file organizer automation bot.
Sorts files in any folder into categorized subfolders.
Run: python filebot.py
"""

import os
import sys
import shutil
import logging
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# ── File Type Rules ────────────────────────────────────────────────────────────
# Add or edit extensions here to customize sorting behaviour.

FILE_RULES = {
    "Images":        [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg",
                      ".webp", ".tiff", ".ico", ".heic", ".raw"],
    "Videos":        [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv",
                      ".webm", ".m4v", ".mpeg", ".mpg"],
    "Audio":         [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma",
                      ".m4a", ".opus", ".aiff"],
    "Documents":     [".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt",
                      ".pages", ".tex", ".md", ".epub"],
    "Spreadsheets":  [".xls", ".xlsx", ".csv", ".ods", ".numbers"],
    "Presentations": [".ppt", ".pptx", ".odp", ".key"],
    "Archives":      [".zip", ".rar", ".tar", ".gz", ".7z", ".bz2",
                      ".xz", ".tgz", ".dmg", ".iso"],
    "Code":          [".py", ".js", ".ts", ".html", ".css", ".java",
                      ".cpp", ".c", ".h", ".rb", ".go", ".rs", ".php",
                      ".swift", ".kt", ".sh", ".bat", ".json", ".xml",
                      ".yaml", ".yml", ".toml", ".sql"],
    "Executables":   [".exe", ".msi", ".app", ".deb", ".rpm", ".apk"],
    "Fonts":         [".ttf", ".otf", ".woff", ".woff2", ".eot"],
    "Design":        [".psd", ".ai", ".xd", ".fig", ".sketch",
                      ".obj", ".fbx", ".blend", ".stl"],
}

# ── ANSI Colors ───────────────────────────────────────────────────────────────

class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    GREEN   = "\033[38;5;84m"
    YELLOW  = "\033[38;5;220m"
    CYAN    = "\033[38;5;117m"
    GREY    = "\033[38;5;245m"
    WHITE   = "\033[38;5;255m"
    RED     = "\033[38;5;203m"
    ORANGE  = "\033[38;5;215m"

def cp(text, color=C.RESET, bold=False, end="\n"):
    print(f"{C.BOLD if bold else ''}{color}{text}{C.RESET}", end=end)

def div(char="─", width=60, color=C.GREY):
    print(f"{color}{char * width}{C.RESET}")

# ── Logging ───────────────────────────────────────────────────────────────────

LOG_FILE = Path("filebot.log")

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("filebot")

# ── Core Logic ────────────────────────────────────────────────────────────────

def get_category(file: Path) -> str:
    """Return the category name for a file, or 'Misc' if unknown."""
    ext = file.suffix.lower()
    for category, extensions in FILE_RULES.items():
        if ext in extensions:
            return category
    return "Misc"


def scan_folder(folder: Path) -> list:
    """
    Return a list of (file_path, category) tuples for all files
    directly in the folder. Skips files already inside category subdirs.
    """
    known_dirs = set(FILE_RULES.keys()) | {"Misc"}
    results = []
    for item in folder.iterdir():
        if item.is_file():
            results.append((item, get_category(item)))
    return results


def preview_sort(files: list) -> dict:
    """Build {category: [file_paths]} without moving anything."""
    plan = defaultdict(list)
    for file, category in files:
        plan[category].append(file)
    return dict(plan)


def sort_files(folder: Path, files: list, dry_run=False, on_conflict="rename") -> dict:
    """
    Move files into category subfolders.
    on_conflict: 'rename' | 'skip' | 'overwrite'
    Returns stats dict.
    """
    stats = {"moved": 0, "skipped": 0, "errors": 0}

    for file, category in files:
        dest_dir = folder / category
        if not dry_run:
            dest_dir.mkdir(exist_ok=True)

        dest = dest_dir / file.name

        if dest.exists() and not dry_run:
            if on_conflict == "skip":
                cp(f"  {C.GREY}SKIP  {file.name}{C.RESET}")
                log.info("SKIP  %s  (already exists)", file.name)
                stats["skipped"] += 1
                continue
            elif on_conflict == "rename":
                stem, suffix, n = file.stem, file.suffix, 1
                while dest.exists():
                    dest = dest_dir / f"{stem}_{n}{suffix}"
                    n += 1
            # overwrite: fall through

        try:
            if dry_run:
                cp(f"  {C.CYAN}DRY{C.RESET}   {C.GREY}{file.name}  →  {category}/{C.RESET}")
                log.info("DRY   %s  →  %s/", file.name, category)
            else:
                shutil.move(str(file), str(dest))
                cp(f"  {C.GREEN}MOVE{C.RESET}  {file.name}  {C.GREY}→  {category}/{C.RESET}")
                log.info("MOVE  %s  →  %s", file.name, dest)
            stats["moved"] += 1
        except Exception as e:
            cp(f"  {C.RED}ERR   {file.name}  —  {e}{C.RESET}")
            log.error("ERR   %s  —  %s", file.name, e)
            stats["errors"] += 1

    return stats


def undo_last_sort(folder: Path) -> int:
    """Move all files from category subfolders back to the root folder."""
    known_dirs = set(FILE_RULES.keys()) | {"Misc"}
    moved = 0
    for subdir in folder.iterdir():
        if not (subdir.is_dir() and subdir.name in known_dirs):
            continue
        for file in subdir.iterdir():
            if not file.is_file():
                continue
            dest = folder / file.name
            if dest.exists():
                stem, suffix, n = file.stem, file.suffix, 1
                while dest.exists():
                    dest = folder / f"{stem}_{n}{suffix}"
                    n += 1
            shutil.move(str(file), str(dest))
            cp(f"  {C.YELLOW}UNDO{C.RESET}  {file.name}  {C.GREY}←  {subdir.name}/{C.RESET}")
            log.info("UNDO  %s  ←  %s/", file.name, subdir.name)
            moved += 1
        try:
            subdir.rmdir()  # remove if now empty
        except OSError:
            pass
    return moved

# ── Display Helpers ───────────────────────────────────────────────────────────

ICONS = {
    "Images": "🖼 ", "Videos": "🎬", "Audio": "🎵",
    "Documents": "📄", "Spreadsheets": "📊", "Presentations": "📋",
    "Archives": "🗜 ", "Code": "💻", "Executables": "⚙️ ",
    "Fonts": "🔤", "Design": "🎨", "Misc": "📦",
}

def icon(cat): return ICONS.get(cat, "📁")


def print_banner():
    print()
    div("═")
    cp("  🤖  FILEBOT — File Organizer Bot", C.GREEN, bold=True)
    cp("  Entry-level automation  •  No API key required", C.GREY)
    div("═")
    print()


def print_preview(plan: dict):
    total = sum(len(v) for v in plan.values())
    cp(f"\n  Preview — {total} file(s) will be sorted:\n", C.CYAN, bold=True)
    for cat in sorted(plan):
        files = plan[cat]
        cp(f"  {icon(cat)}  {C.YELLOW}{cat:<16}{C.RESET}  {C.GREY}{len(files)} file(s){C.RESET}")
        for f in files[:3]:
            cp(f"       {C.GREY}{f.name}{C.RESET}")
        if len(files) > 3:
            cp(f"       {C.GREY}… and {len(files) - 3} more{C.RESET}")
    print()


def print_stats(stats: dict, dry_run=False):
    label = "DRY RUN COMPLETE" if dry_run else "DONE"
    print()
    div()
    cp(f"  {label}", C.CYAN, bold=True)
    cp(f"  {C.GREEN}Moved    {stats['moved']}{C.RESET}")
    if stats["skipped"]:
        cp(f"  {C.GREY}Skipped  {stats['skipped']}{C.RESET}")
    if stats["errors"]:
        cp(f"  {C.RED}Errors   {stats['errors']}{C.RESET}")
    cp(f"  Log  →  {LOG_FILE}", C.GREY)
    div()
    print()


def print_summary(folder: Path):
    files = scan_folder(folder)
    if not files:
        cp("  No files found in that folder.\n", C.GREY)
        return
    plan = preview_sort(files)
    total = sum(len(v) for v in plan.values())
    cp(f"\n  {C.WHITE}{total} file(s) in  {folder}{C.RESET}\n")
    for cat in sorted(plan):
        bar = "█" * min(20, len(plan[cat]))
        cp(f"  {icon(cat)}  {C.YELLOW}{cat:<16}{C.RESET}  "
           f"{C.CYAN}{bar:<20}{C.RESET}  {C.GREY}{len(plan[cat])}{C.RESET}")
    print()


def view_log(n=30):
    if not LOG_FILE.exists():
        cp("  No log yet. Run a sort first.\n", C.GREY)
        return
    lines = LOG_FILE.read_text().splitlines()[-n:]
    print()
    div()
    cp(f"  LOG  (last {len(lines)} entries)", C.CYAN, bold=True)
    div()
    for line in lines:
        col = C.GREEN if "MOVE" in line else C.YELLOW if "UNDO" in line \
              else C.RED if "ERR" in line else C.GREY
        cp(f"  {line}", col)
    div()
    print()


def show_rules():
    print()
    div()
    cp("  FILE TYPE RULES  (edit FILE_RULES in filebot.py to customise)", C.CYAN, bold=True)
    div()
    for cat, exts in FILE_RULES.items():
        preview = "  ".join(exts[:7]) + ("  …" if len(exts) > 7 else "")
        cp(f"  {icon(cat)}  {C.YELLOW}{cat:<16}{C.RESET}  {C.GREY}{preview}{C.RESET}")
    div()
    print()

# ── Folder Picker ─────────────────────────────────────────────────────────────

QUICK_FOLDERS = {
    "1": Path.home() / "Downloads",
    "2": Path.home() / "Desktop",
    "3": Path.home() / "Documents",
}

def pick_folder():
    print()
    div()
    cp("  CHOOSE A FOLDER", C.CYAN, bold=True)
    div()
    for k, p in QUICK_FOLDERS.items():
        exists_mark = C.GREEN + "✓" if p.exists() else C.GREY + "✗"
        cp(f"  {C.YELLOW}[{k}]{C.RESET}  {C.WHITE}{p}  {exists_mark}{C.RESET}")
    cp(f"  {C.YELLOW}[c]{C.RESET}  {C.GREY}Enter a custom path{C.RESET}")
    cp(f"  {C.YELLOW}[b]{C.RESET}  {C.GREY}Back{C.RESET}")
    div()
    cp("  Choice › ", C.YELLOW, bold=True, end="")
    try:
        choice = input("").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return None

    if choice == "b":
        return None
    if choice in QUICK_FOLDERS:
        p = QUICK_FOLDERS[choice]
        if not p.exists():
            cp(f"  Folder not found: {p}", C.RED)
            return None
        return p
    if choice == "c":
        cp("  Path › ", C.YELLOW, bold=True, end="")
        try:
            raw = input("").strip().strip('"').strip("'")
        except (EOFError, KeyboardInterrupt):
            return None
        p = Path(raw).expanduser()
        if not p.is_dir():
            cp(f"  Not a valid folder: {p}", C.RED)
            return None
        return p
    cp("  Invalid choice.", C.GREY)
    return None


def pick_conflict():
    print()
    cp("  If a file with the same name already exists at the destination:", C.GREY)
    cp(f"  {C.YELLOW}[1]{C.RESET}  Rename   — add a number suffix   {C.GREY}← default{C.RESET}")
    cp(f"  {C.YELLOW}[2]{C.RESET}  Skip     — leave the original in place")
    cp(f"  {C.YELLOW}[3]{C.RESET}  Overwrite — replace the destination")
    cp("  Choice [1] › ", C.YELLOW, bold=True, end="")
    try:
        c = input("").strip()
    except (EOFError, KeyboardInterrupt):
        return "rename"
    return {"1": "rename", "2": "skip", "3": "overwrite"}.get(c, "rename")

# ── Main Menu ─────────────────────────────────────────────────────────────────

MENU = [
    ("1", "Sort a folder       — move files into subfolders by type"),
    ("2", "Dry run             — preview what would happen, no changes made"),
    ("3", "Scan & summarise    — see a breakdown of files in a folder"),
    ("4", "Undo last sort      — move files back to the root folder"),
    ("5", "View log            — see recent activity"),
    ("6", "Show file rules     — see which extensions go where"),
    ("q", "Quit"),
]

def print_menu():
    print()
    div("═")
    cp("  MAIN MENU", C.CYAN, bold=True)
    div("═")
    for key, desc in MENU:
        cp(f"  {C.YELLOW}[{key}]{C.RESET}  {C.GREY}{desc}{C.RESET}")
    div("═")
    cp("  Choice › ", C.YELLOW, bold=True, end="")

# ── Entry Point ───────────────────────────────────────────────────────────────

def main():
    print_banner()
    cp("  Sorts your files into tidy subfolders — no API key needed.", C.GREY)
    cp("  Always do a Dry Run first to preview changes.\n", C.GREY)

    while True:
        print_menu()
        try:
            choice = input("").strip().lower()
        except (EOFError, KeyboardInterrupt):
            cp("\n\n  Goodbye!\n", C.GREEN)
            break

        if choice in ("1", "2"):
            dry = choice == "2"
            folder = pick_folder()
            if not folder:
                continue

            files = scan_folder(folder)
            if not files:
                cp("\n  No files to sort in that folder.\n", C.GREY)
                continue

            plan = preview_sort(files)
            print_preview(plan)

            conflict = "rename"
            if not dry:
                conflict = pick_conflict()
                cp(f"\n  Sort {len(files)} file(s) in {folder} ?  ", C.WHITE, end="")
                cp(f"{C.YELLOW}[y/n]{C.RESET} › ", end="")
                try:
                    if input("").strip().lower() != "y":
                        cp("  Cancelled.", C.GREY)
                        continue
                except (EOFError, KeyboardInterrupt):
                    continue

            print()
            stats = sort_files(folder, files, dry_run=dry, on_conflict=conflict)
            print_stats(stats, dry_run=dry)

        elif choice == "3":
            folder = pick_folder()
            if folder:
                print_summary(folder)

        elif choice == "4":
            folder = pick_folder()
            if not folder:
                continue
            cp(f"\n  Undo sort in {folder} ?  ", C.WHITE, end="")
            cp(f"{C.YELLOW}[y/n]{C.RESET} › ", end="")
            try:
                if input("").strip().lower() != "y":
                    cp("  Cancelled.", C.GREY)
                    continue
            except (EOFError, KeyboardInterrupt):
                continue
            print()
            n = undo_last_sort(folder)
            cp(f"\n  ✓  Moved {n} file(s) back to root.\n" if n
               else "\n  Nothing to undo.\n", C.GREEN if n else C.GREY)

        elif choice == "5":
            view_log()

        elif choice == "6":
            show_rules()

        elif choice == "q":
            cp("\n  Goodbye!\n", C.GREEN)
            break

        else:
            cp("  Unknown option — try again.", C.GREY)


if __name__ == "__main__":
    main()
