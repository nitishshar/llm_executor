"""CLI entrypoint using Typer."""

import logging
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from llm_batch_runner.config import AppConfig
from llm_batch_runner.prompts import PromptRegistry
from llm_batch_runner.runner import BatchRunner

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

app = typer.Typer(
    name="llm-batch-runner",
    help="Run LLM prompts over tabular or JSON data",
    add_completion=False,
)
console = Console()


@app.command()
def list_prompts(
    prompt_packs_dir: Path = typer.Option(
        Path("prompt_packs"),
        "--prompt-packs-dir",
        "-p",
        help="Directory containing prompt definition files",
    ),
):
    """List all available prompt definitions."""
    registry = PromptRegistry(prompt_packs_dir)
    prompts = registry.list_all()

    if not prompts:
        console.print(f"[yellow]No prompts found in {prompt_packs_dir}[/yellow]")
        return

    table = Table(title="Available Prompts")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Description", style="white")
    table.add_column("Model", style="magenta")

    for prompt in prompts:
        table.add_row(
            prompt.id,
            prompt.name,
            prompt.description or "",
            prompt.model,
        )

    console.print(table)


@app.command()
def run(
    prompt_id: str = typer.Argument(..., help="ID of the prompt to use"),
    input_file: Path = typer.Argument(..., help="Input data file (CSV, Excel, or JSON)"),
    output_file: Path = typer.Option(
        None,
        "--output",
        "-o",
        help="Output file path (default: input_file with _output suffix)",
    ),
    prompt_packs_dir: Path = typer.Option(
        Path("prompt_packs"),
        "--prompt-packs-dir",
        "-p",
        help="Directory containing prompt definition files",
    ),
    api_key: Optional[str] = typer.Option(
        None,
        "--api-key",
        "-k",
        help="LLM API key (overrides environment variable)",
    ),
    provider: Optional[str] = typer.Option(
        None,
        "--provider",
        help="LLM provider (openai, generic, etc.)",
    ),
    base_url: Optional[str] = typer.Option(
        None,
        "--base-url",
        help="Base URL for LLM API (for generic providers)",
    ),
):
    """Run a prompt over input data."""
    # Load configuration
    config = AppConfig.default()
    config.prompt_packs_dir = prompt_packs_dir

    # Override LLM config from CLI args
    if api_key:
        config.llm_config.api_key = api_key
    if provider:
        config.llm_config.provider = provider
    if base_url:
        config.llm_config.base_url = base_url

    # Load prompt
    registry = PromptRegistry(prompt_packs_dir)
    prompt = registry.get(prompt_id)

    if not prompt:
        console.print(f"[red]Error: Prompt '{prompt_id}' not found[/red]")
        console.print(f"[yellow]Use 'list-prompts' to see available prompts[/yellow]")
        raise typer.Exit(1)

    # Determine output file
    if output_file is None:
        input_path = Path(input_file)
        suffix = input_path.suffix
        output_file = input_path.parent / f"{input_path.stem}_output{suffix}"

    # Validate input file
    if not input_file.exists():
        console.print(f"[red]Error: Input file not found: {input_file}[/red]")
        raise typer.Exit(1)

    # Run the batch process
    console.print(f"[green]Running prompt '{prompt.name}' over {input_file}[/green]")
    console.print(f"[cyan]Output will be saved to: {output_file}[/cyan]")

    runner = BatchRunner(config)
    try:
        results = runner.run(prompt, input_file, output_file)
        console.print(f"[green]✓ Successfully processed {len(results)} rows[/green]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def info(
    prompt_id: str = typer.Argument(..., help="ID of the prompt to show"),
    prompt_packs_dir: Path = typer.Option(
        Path("prompt_packs"),
        "--prompt-packs-dir",
        "-p",
        help="Directory containing prompt definition files",
    ),
):
    """Show detailed information about a prompt."""
    registry = PromptRegistry(prompt_packs_dir)
    prompt = registry.get(prompt_id)

    if not prompt:
        console.print(f"[red]Error: Prompt '{prompt_id}' not found[/red]")
        raise typer.Exit(1)

    console.print(f"\n[bold cyan]{prompt.name}[/bold cyan]")
    console.print(f"[dim]ID: {prompt.id}[/dim]\n")

    if prompt.description:
        console.print(f"[white]{prompt.description}[/white]\n")

    console.print("[bold]System Prompt:[/bold]")
    console.print(f"[white]{prompt.system_prompt}[/white]\n")

    if prompt.user_prompt_template:
        console.print("[bold]User Prompt Template:[/bold]")
        console.print(f"[white]{prompt.user_prompt_template}[/white]\n")

    console.print(f"[bold]Model:[/bold] {prompt.model}")
    console.print(f"[bold]Temperature:[/bold] {prompt.temperature}")
    if prompt.max_tokens:
        console.print(f"[bold]Max Tokens:[/bold] {prompt.max_tokens}")

    if prompt.metadata:
        console.print(f"\n[bold]Metadata:[/bold]")
        for key, value in prompt.metadata.items():
            console.print(f"  {key}: {value}")


def main():
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()

