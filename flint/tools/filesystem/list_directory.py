from flint.core.workspace import Workspace


IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
}


def list_directory(
    workspace: Workspace,
    path: str = ".",
) -> list[str]:

    directory = workspace.resolve_path(path)

    if not directory.exists():
        raise FileNotFoundError(f"Path does not exist: {path}")

    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {path}")

    relative_path = directory.relative_to(workspace.root)

    if any(is_ignored(part) for part in relative_path.parts):
        raise PermissionError("Access to ignored path denied")
        
    directories: list[str] = []
    files: list[str] = []

    for item in directory.iterdir():

        if item.is_symlink() or is_ignored(item.name):
            continue

        if item.name in IGNORED_DIRECTORIES:
            continue

        if item.name == ".env" or item.name.startswith(".env."):
            continue

        if item.is_dir():
            directories.append(item.name + "/")

        elif item.is_file():
            files.append(item.name)

    directories.sort(key=str.lower)
    files.sort(key=str.lower)

    return directories + files


def is_ignored(name: str) -> bool:
    return (
        name in IGNORED_DIRECTORIES
        or name == ".env"
        or name.startswith(".env.")
    )