IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
}


def is_ignored(name: str) -> bool:
    return (
        name in IGNORED_DIRECTORIES
        or name == ".env"
        or name.startswith(".env.")
    )
