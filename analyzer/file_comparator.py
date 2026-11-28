
from pathlib import Path
import difflib

IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules"
}


def get_python_files(folder):
    files = {}
    folder = Path(folder)

    for path in folder.rglob("*.py"):

        # Ignore directories and consider only actual Python files
        if not path.is_file():
            continue

        # Ignore virtual environments and unnecessary directories
        if any(part in IGNORE_DIRS for part in path.relative_to(folder).parts):
            continue

        relative_path = path.relative_to(folder).as_posix()

        files[relative_path] = path.read_text(
            encoding="utf-8",
            errors="replace"
        )

    return files


def compare_projects(old_folder, new_folder):

    old_files = get_python_files(old_folder)
    new_files = get_python_files(new_folder)

    old_names = set(old_files.keys())
    new_names = set(new_files.keys())

    added = sorted(new_names - old_names)
    deleted = sorted(old_names - new_names)

    modified = []
    unchanged = []

    diffs = {}

    for filename in sorted(old_names & new_names):

        if old_files[filename] == new_files[filename]:
            unchanged.append(filename)

        else:
            modified.append(filename)

            diff = difflib.unified_diff(
                old_files[filename].splitlines(),
                new_files[filename].splitlines(),
                fromfile=f"Old/{filename}",
                tofile=f"New/{filename}",
                lineterm=""
            )

            diffs[filename] = list(diff)

    return {
        "summary": {
            "added": len(added),
            "deleted": len(deleted),
            "modified": len(modified),
            "unchanged": len(unchanged)
        },
        "added": added,
        "deleted": deleted,
        "modified": modified,
        "unchanged": unchanged,
        "diffs": diffs
    }
