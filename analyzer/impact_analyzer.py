
from collections import deque


def find_affected_files(changed_files, dependencies):

    reverse_dependencies = {}

    for file_name, imported_modules in dependencies.items():

        for module in imported_modules:

            module_name = module.replace(".", "/")

            for possible_file in dependencies:

                possible_module = (
                    possible_file
                    .replace("\\", "/")
                    .removesuffix(".py")
                )

                if (
                    module_name == possible_module
                    or module_name == possible_module.split("/")[-1]
                ):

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
