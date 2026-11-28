
from collections import deque


def get_module_paths(file_name):
    """
    Convert a Python file path into possible import module paths.

    Example:
    src/click/__init__.py -> click, src.click
    src/click/core.py     -> click.core, src.click.core
    """
    file_path = file_name.replace("\\", "/")

    if not file_path.endswith(".py"):
        return set()

    module_path = file_path[:-3]
    module_paths = {module_path.replace("/", ".")}

    # Handle package initialization files.
    if module_path.endswith("/__init__"):
        package_path = module_path[:-len("/__init__")]
        module_paths.add(package_path.replace("/", "."))

        if package_path.startswith("src/"):
            module_paths.add(
                package_path[len("src/"):].replace("/", ".")
            )

    # Handle src-layout projects.
    if module_path.startswith("src/"):
        module_paths.add(
            module_path[len("src/"):].replace("/", ".")
        )

    return module_paths


def find_affected_files(changed_files, dependencies):

    reverse_dependencies = {}

    for file_name, imported_modules in dependencies.items():

        for module in imported_modules:

            for possible_file in dependencies:

                possible_modules = get_module_paths(possible_file)

                # Match complete module paths, not just basenames.
                if module in possible_modules:

                    reverse_dependencies.setdefault(
                        possible_file, set()
                    ).add(file_name)

    affected_files = set()
    queue = deque(changed_files)

    while queue:

        current_file = queue.popleft()

        for dependent in reverse_dependencies.get(current_file, set()):

            if dependent not in affected_files and dependent not in changed_files:

                affected_files.add(dependent)
                queue.append(dependent)

    return sorted(affected_files)
