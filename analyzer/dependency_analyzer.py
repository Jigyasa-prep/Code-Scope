
import ast
from pathlib import Path


IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules"
}


def resolve_relative_import(relative_path, node):
    """
    Resolve Python relative imports into project module paths.

    Example:
    src/package/app.py:
        from . import utils
        -> src.package.utils

        from .core import helper
        -> src.package.core
    """

    if node.level == 0:
        return set()

    package_parts = list(
        Path(relative_path).parent.parts
    )

    # Move up according to the relative import level.
    levels_to_remove = node.level - 1

    if levels_to_remove >= len(package_parts):
        return set()

    if levels_to_remove:
        package_parts = package_parts[:-levels_to_remove]

    base_module = ".".join(package_parts)

    if not base_module:
        return set()

    imported_modules = {base_module}

    if node.module:
        resolved_module = f"{base_module}.{node.module}"
        imported_modules.add(resolved_module)
    else:
        resolved_module = base_module

    for alias in node.names:

        if alias.name != "*":
            imported_modules.add(
                f"{resolved_module}.{alias.name}"
            )

    return imported_modules


def analyze_dependencies(project_folder):

    project_folder = Path(project_folder)

    python_files = [
        path
        for path in project_folder.rglob("*.py")
        if path.is_file()
        and not any(
            part in IGNORE_DIRS
            for part in path.relative_to(project_folder).parts
        )
    ]

    dependencies = {}

    for file_path in python_files:

        relative_path = file_path.relative_to(
            project_folder
        ).as_posix()

        try:
            source_code = file_path.read_text(
                encoding="utf-8",
                errors="replace"
            )

            tree = ast.parse(source_code)

            imported_modules = set()

            for node in ast.walk(tree):

                # Handle: import package
                # Handle: import package.module
                if isinstance(node, ast.Import):

                    for alias in node.names:
                        imported_modules.add(alias.name)

                # Handle absolute and relative imports.
                elif isinstance(node, ast.ImportFrom):

                    if node.level > 0:
                        imported_modules.update(
                            resolve_relative_import(
                                relative_path, node
                            )
                        )

                    elif node.module:

                        imported_modules.add(node.module)

                        for alias in node.names:

                            if alias.name != "*":
                                imported_modules.add(
                                    f"{node.module}.{alias.name}"
                                )

            dependencies[relative_path] = sorted(
                imported_modules
            )

        except (SyntaxError, ValueError):
            dependencies[relative_path] = []

    return dependencies
