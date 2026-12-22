"""Registering the tools in langchain for the sending them to the model while calling the api"""

from langchain_core.tools import tool

from flint.core.workspace import Workspace
from flint.tools.filesystem.list_directory import list_directory
from flint.tools.filesystem.read_file import read_file
from flint.tools.filesystem.search_files import search_files


def create_tools(workspace: Workspace):

    @tool("list_directory")
    def list_directory_tool(path: str = ".") -> list[str]:
        """List files and directories inside the workspace."""
        return list_directory(workspace, path)

    @tool("read_file")
    def read_file_tool(
        path: str,
        start_line: int = 1,
        end_line: int | None = None,
    ) -> str:
        """Read a source file with optional line ranges."""
        return read_file(
            workspace, path, start_line, end_line
        )

    @tool("search_files")
    def search_files_tool(
        query: str,
        path: str = ".",
        case_sensitive: bool = False,
        max_results: int = 50,
    ) -> list[str]:
        """Recursively search workspace files for literal text."""
        return search_files(
            workspace, query, path,
            case_sensitive, max_results
        )

    return [
        list_directory_tool,
        read_file_tool,
        search_files_tool,
    ]