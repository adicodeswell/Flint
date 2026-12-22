from pathlib import Path


class Workspace:

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

        if not self.root.exists():
            raise FileNotFoundError("Workspace does not exist")

        if not self.root.is_dir():
            raise NotADirectoryError("Workspace must be a directory")

    def resolve_path(self, path: str) -> Path:

        if Path(path).is_absolute():
            raise PermissionError("Absolute paths are not allowed")

        requested_path = (self.root / path).resolve()

        if not requested_path.is_relative_to(self.root):
            raise PermissionError("Path outside workspace")

        return requested_path