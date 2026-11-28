
import ast
from pathlib import Path


IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules"
}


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

                # Handle: from package import module
                # Handle: from package import function
                elif isinstance(node, ast.ImportFrom):

                    if node.module:

                        # Record the parent package
                        imported_modules.add(node.module)

                        # Record possible submodule imports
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
