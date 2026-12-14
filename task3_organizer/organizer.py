import argparse
import os
import shutil
from pathlib import Path

EXTENSION_MAP: dict[str, str] = {
    # Documents
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".rtf": "Documents",
    ".odt": "Documents",
    ".xls": "Documents",
    ".xlsx": "Documents",
    ".csv": "Documents",
    ".ppt": "Documents",
    ".pptx": "Documents",
    ".md": "Documents",
    # Images
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".webp": "Images",
    ".svg": "Images",
    ".bmp": "Images",
    ".ico": "Images",
    # Videos
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".avi": "Videos",
    ".mov": "Videos",
    ".wmv": "Videos",
    ".flv": "Videos",
    ".webm": "Videos",
    # Archives
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    ".bz2": "Archives",
    ".xz": "Archives",
    # Code
    ".py": "Code",
    ".c": "Code",
    ".cpp": "Code",
    ".h": "Code",
    ".hpp": "Code",
    ".js": "Code",
    ".ts": "Code",
    ".html": "Code",
    ".css": "Code",
    ".json": "Code",
    ".xml": "Code",
    ".sql": "Code",
    ".sh": "Code",
    ".php": "Code",
}


def resolve_collision(target_dir: Path, filename: str) -> Path:
    candidate = target_dir / filename
    if not candidate.exists():
        return candidate

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    while True:
        numbered = target_dir / f"{stem}_{counter}{suffix}"
        if not numbered.exists():
            return numbered
        counter += 1


def organize_directory(target_path: Path, default_folder: str = "Other") -> dict[str, int]:
    if not target_path.exists() or not target_path.is_dir():
        raise NotADirectoryError(f"Target directory does not exist: {target_path}")

    counts: dict[str, int] = {}
    moved_total = 0
    errors_total = 0

    with os.scandir(target_path) as entries:
        for entry in entries:
            if not entry.is_file():
                continue

            src = Path(entry.path)
            ext = src.suffix.lower()
            category = EXTENSION_MAP.get(ext, default_folder)
            dest_folder = target_path / category

            try:
                dest_folder.mkdir(parents=True, exist_ok=True)
                dest_file = resolve_collision(dest_folder, src.name)
                shutil.move(str(src), str(dest_file))
                counts[category] = counts.get(category, 0) + 1
                moved_total += 1
                print(f"[MOVED] {src.name} -> {category}/{dest_file.name}")
            except (PermissionError, FileExistsError, OSError) as exc:
                errors_total += 1
                print(f"[ERROR] Could not move '{src.name}': {exc}")

    return {
        "moved_total": moved_total,
        "errors_total": errors_total,
        **counts,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organize files in a directory into category subfolders by file extension."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=str(Path.home() / "Downloads"),
        help="Path to the directory to organize (defaults to ~/Downloads).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    target = Path(args.directory).expanduser().resolve()
    print(f"Organizing directory: {target}\n")

    try:
        summary = organize_directory(target)
    except NotADirectoryError as exc:
        print(f"[FAILED] {exc}")
        return

    moved = summary.pop("moved_total", 0)
    errors = summary.pop("errors_total", 0)

    print("\n=== Execution Summary ===")
    if summary:
        for category, count in sorted(summary.items()):
            print(f"  {category:12s}: {count} file(s)")
    else:
        print("  No files relocated.")
    print("-" * 27)
    print(f"  Total files relocated : {moved}")
    print(f"  Errors encountered    : {errors}")


if __name__ == "__main__":
    main()