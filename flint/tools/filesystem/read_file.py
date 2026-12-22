from flint.core.workspace import Workspace
from flint.tools.filesystem.filters import is_ignored

MAX_FILE_SIZE = 1024 * 1024
MAX_LINES = 300


def read_file(
    workspace: Workspace,
    path: str,
    start_line: int = 1,
    end_line: int | None = None,
) -> str:
    file = workspace.resolve_path(path)

    relative_path = file.relative_to(workspace.root)

    if any(is_ignored(part) for part in relative_path.parts):
        raise PermissionError("Access to ignored path denied")

    if not file.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if not file.is_file():
        raise ValueError(f"Not a regular file: {path}")

    if file.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("File exceeds maximum allowed size")

    try:
        with file.open("rb") as f:
            data = f.read(MAX_FILE_SIZE + 1)

        if len(data) > MAX_FILE_SIZE:
            raise ValueError("File exceeds maximum allowed size")

        if b"\x00" in data:
            raise ValueError("Binary file is not supported")

        lines = data.decode("utf-8").splitlines()

    except UnicodeDecodeError as e:
        raise ValueError("Unsupported file encoding") from e


    if start_line < 1:
        raise ValueError("Invalid start line")
    
    if end_line is not None and end_line < start_line:
        raise ValueError("Invalid end line")
    
    if not lines:
        return ""
    
    if start_line > len(lines):
        raise ValueError("Start line exceeds file length")

    if end_line is None:
        end_line = len(lines)

    end_line = min(
        end_line,
        len(lines),
        start_line + MAX_LINES - 1
    )


    result = []

    for number, line in enumerate(
        lines[start_line - 1:end_line],
        start=start_line
    ):
        result.append(f"{number}: {line}")

    return "\n".join(result)