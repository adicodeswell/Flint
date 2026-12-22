import os

from flint.core.workspace import Workspace
from flint.tools.filesystem.filters import is_ignored
from flint.tools.filesystem.read_file import MAX_FILE_SIZE

from pathlib import Path

def search_files(
    workspace: Workspace,
    query: str,
    path: str = ".",
    case_sensitive: bool = False,
    max_results: int = 50,
) -> list[str]:

    # Input Validations
    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if max_results < 1 or max_results > 50:
        raise ValueError("max_results must be between 1 and 50")

    directory = workspace.resolve_path(path)

    relative_path = directory.relative_to(workspace.root)

    if any(is_ignored(part) for part in relative_path.parts):
        raise PermissionError("Access to ignored path denied")

    if not directory.exists():
        raise FileNotFoundError(f"Path not found: {path}")

    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {path}")

    # OS WALK - It recursively searches the directory
    for root, dirs, files in os.walk(directory):
        print(root)
        print(dirs)
        print(files)

    results = []

    if not case_sensitive:
        query = query.casefold()

    for root, dirs, files in os.walk(
        directory,
        followlinks=False
    ):
        dirs[:] = sorted(
            name for name in dirs
            if not is_ignored(name)
            and not (Path(root) / name).is_symlink()
        )

        for name in sorted(files):
            if is_ignored(name):
                continue

            file = Path(root) / name

            if file.is_symlink():
                continue

            # Reading and searching each file
            try:
                    relative = file.relative_to(workspace.root)
                    file = workspace.resolve_path(str(relative))

                    if any(is_ignored(part) for part in
                           file.relative_to(workspace.root).parts):
                        continue
                    
                    if not file.is_file():
                        continue
                    
                    if file.stat().st_size > MAX_FILE_SIZE:
                        continue
                    
                    with file.open("rb") as f:
                        data = f.read(MAX_FILE_SIZE + 1)

                    if len(data) > MAX_FILE_SIZE:
                        continue
                    
                    if b"\x00" in data:
                        continue
                    
                    lines = data.decode("utf-8").splitlines()

            except (OSError, UnicodeDecodeError):
                continue

            for number, line in enumerate(lines, start=1):
                text = line
    
                if not case_sensitive:
                    text = text.casefold()
    
                if query in text:
                    results.append(
                        f"{relative}:{number}: {line}"
                    )
    
                if len(results) >= max_results:
                    return results

    return results