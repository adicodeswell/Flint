from pydantic import ValidationError
from rich.console import Console
from rich.panel import Panel

from pathlib import Path

from flint.agent.graph import build_graph
from flint.agent.prompts import SYSTEM_PROMPT
from flint.agent.runner import run_turn

from flint.core.workspace import Workspace

from flint.core.config import Settings
from flint.llm.factory import create_model
from flint.memory.history import ConversationHistory

console = Console()

def display_banner(settings: Settings) -> None:
    console.print(
        Panel(
            "[bold cyan]Flint[/bold cyan] [dim]v0.1.0[/dim]\n"
            "Your AI coding assistant\n\n"
            f"[cyan]Provider:[/cyan] {settings.flint_provider}\n"
            f"[cyan]Model:[/cyan] {settings.flint_model}\n\n"
            "[dim]Type /help for available commands[/dim]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


def get_user_input() -> str:
    return console.input("[bold cyan]❯ [/bold cyan]").strip()


def handle_command(command: str, history: ConversationHistory) -> bool:
    if command == "/exit":
        return False

    if command == "/help":
        console.print("[bold]Available commands[/bold]")
        console.print("  [cyan]/help[/cyan]  Show available commands")
        console.print("  [cyan]/exit[/cyan]  Exit Flint")
        console.print("  [cyan]/clear[/cyan]  Clear Conversation history")

    elif command == "/clear":
        history.clear()
        console.print("[green]Conversation cleared.[/green]")

    elif command.startswith("/"):
        console.print(
            f"Unknown command: {command}",
            style="yellow",
            markup=False,
        )

    return True


def main() -> None:
    try:
        settings = Settings()
        model = create_model(settings)
        
        workspace = Workspace(Path.cwd())
        graph = build_graph(model, workspace)


    except ValidationError as error:
        for issue in error.errors():
            field = issue["loc"][0] if issue["loc"] else "settings"
            console.print(
                f"Configuration error [{field}]: {issue['msg']}",
                style="red",
                markup=False,
            )
        return

    except (ValueError, NotImplementedError) as error:
        console.print(
            f"Configuration error: {error}",
            style="red",
            markup=False,
        )
        return

    except ImportError:
            console.print(
                "Required model integration is not installed.",
                style="red",
            )
            return
    
    display_banner(settings)

    history = ConversationHistory(
        SYSTEM_PROMPT
    )

    while True:

        try:
        
            user_input = get_user_input()
    
            if not user_input:
                continue
            
            if user_input.startswith("/"):
            
                if not handle_command(user_input, history):
                    break
                
                continue
            
            run_turn(
                graph,
                history,
                user_input,
                console,
            )
    
        except (KeyboardInterrupt, EOFError):
        
            console.print()
            break
        
    
    console.print("[dim]Goodbye![/dim]")


if __name__ == "__main__":
    main()