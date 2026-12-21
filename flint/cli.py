from rich.console import Console
from rich.panel import Panel

from flint.core.config import Settings

console = Console()

def display_banner(settings: Settings) -> None:
    console.print(
        Panel(
            "[bold cyan]Flint[/bold cyan] [dim]v0.1.0[/dim]\n"
            "Your AI coding assistant\n\n"
            "[dim]Type /help for available commands[/dim]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


def get_user_input() -> str:
    return console.input("[bold cyan]❯ [/bold cyan]").strip()


def handle_command(command: str) -> bool:
    if command == "/exit":
        return False

    if command == "/help":
        console.print("[bold]Available commands[/bold]")
        console.print("  [cyan]/help[/cyan]  Show available commands")
        console.print("  [cyan]/exit[/cyan]  Exit Flint")

    elif command.startswith("/"):
        console.print(
            f"Unknown command: {command}",
            style="yellow",
            markup=False,
        )

    else:
        console.print(f"You entered: {command}", markup=False)

    return True


def main() -> None:
    settings = Settings()
    settings.get_api_key()
    display_banner(settings)

    while True:
        try:
            user_input = get_user_input()

            if not user_input:
                continue

            if not handle_command(user_input):
                break

        except (KeyboardInterrupt, EOFError):
            console.print()
            break

    console.print("[dim]Goodbye![/dim]")


if __name__ == "__main__":
    main()