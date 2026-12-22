from flint.core.workspace import Workspace
from flint.tools.filesystem.filters import is_ignored


def list_directory(
    workspace: Workspace,
    path: str = ".",
) -> list[str]:

    directory = workspace.resolve_path(path)

    relative_path = directory.relative_to(workspace.root)

    if any(is_ignored(part) for part in relative_path.parts):
        raise PermissionError("Access to ignored path denied")

    if not directory.exists():
        raise FileNotFoundError(f"Path does not exist: {path}")

    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {path}")

    directories = []
    files = []

    for item in directory.iterdir():

        if item.is_symlink() or is_ignored(item.name):
            continue

        if item.is_dir():
            directories.append(item.name + "/")
        elif item.is_file():
            files.append(item.name)

    directories.sort(key=str.lower)
    files.sort(key=str.lower)

    return directories + files
