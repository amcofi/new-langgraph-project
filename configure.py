#!/usr/bin/env python3
import json
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich import box
import os
import sys
import toml


AGENT_PATH = os.path.dirname(os.path.abspath(__file__))


def default_agent_name() -> str:
    return os.path.basename(AGENT_PATH)


def available_debug_port() -> int:
    # TODO: Implement a real check for available ports
    return 5678


def available_server_port() -> int:
    # TODO: Implement a real check for available ports
    return 2024


def message(console: Console, message: str):
    console.print(Text(
        f"🛠️   {message}",
        style="white"
    ))


def configure_pyproject_toml(console: Console, name: str, description: str, author_name: str, author_email: str):
    message(console, "Configuring pyproject.toml")
    filename = os.path.join(AGENT_PATH, 'pyproject.toml')

    # Read the existing pyproject.toml
    with open(filename, 'r', encoding='utf-8') as f:
        data = toml.load(f)

    # Update the name and description
    if 'project' in data:
        data['project']['name'] = name
        data['project']['description'] = description
        data['project']['authors'] = [{"name": author_name, "email": author_email}]
    else:
        raise ValueError('[project] section not found in pyproject.toml')

    # Write back the updated pyproject.toml
    with open(filename, 'w', encoding='utf-8') as f:
        toml.dump(data, f)


def configure_vscode_tasks(console: Console, debug_port: str, server_port: str):
    message(console, "Configuring .vscode/tasks.json")
    vscode_dir = os.path.join(AGENT_PATH, '.vscode')
    os.makedirs(vscode_dir, exist_ok=True)
    filename = os.path.join(vscode_dir, 'tasks.json')
    tasks_json = {}

    with open(filename) as f:
        tasks_json = json.load(f)

    env = tasks_json.get("options", {}).get("env", {})
    env["DEBUG_PORT"] = str(debug_port)
    env["SERVER_PORT"] = str(server_port)

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(tasks_json, f, indent=4)


def configure_vscode_launch(console: Console, debug_port: str):
    message(console, "Configuring .vscode/launch.json")
    vscode_dir = os.path.join(AGENT_PATH, '.vscode')
    os.makedirs(vscode_dir, exist_ok=True)
    filename = os.path.join(vscode_dir, 'launch.json')
    launch_json = {}

    with open(filename) as f:
        launch_json = json.load(f)

    configurations = launch_json["configurations"]
    for config in configurations:
        if config.get("name").startswith("Attach to LangGraph"):
            config["name"] = f"Attach to LangGraph on port {debug_port}"
            config["connect"]["port"] = int(debug_port)

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(launch_json, f, indent=4)


def configure_env(console: Console, name: str):
    message(console, "Configuring .env")
    filename = os.path.join(AGENT_PATH, '.env')
    # Create the .env file with LANGSMITH_TRACING=false
    with open(filename, 'w', encoding='utf-8') as f:
        f.write('# This file will be replaced by the configure script.\n')
        f.write('LANGSMITH_TRACING=false\n')
        f.write(f'LANGSMITH_PROJECT={name}\n')


def configure_langgraph(console: Console, name: str):
    message(console, "Configuring langgraph.json")
    filename = os.path.join(AGENT_PATH, 'langgraph.json')
    langgraph_json = {}

    with open(filename) as f:
        langgraph_json = json.load(f)

    graphs = langgraph_json["graphs"]
    if len(graphs) == 1:
        key = list(graphs.keys())[0]
        graphs[name] = graphs.pop(key)
    else:
        raise ValueError("Expected exactly one graph in langgraph.json")

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(langgraph_json, f, indent=4)


def main():
    console = Console()
    
    # Display welcome banner
    welcome_text = Text("Configure new LangGraph agent 🤖", style="bold cyan")
    welcome_panel = Panel(
        Align.center(welcome_text),
        box=box.ROUNDED,
        style="bright_blue",
        padding=(1, 2)
    )
    
    console.print()
    console.print()
    console.print(welcome_panel)
    console.print()
    
    try:
        # Get user's name with a nice prompt
        name = Prompt.ask(
            "[bold green]Name of the agent[/bold green]",
            default=default_agent_name()
        )
        description = Prompt.ask(
            "[bold green]Description of the agent[/bold green]",
            default="A new LangGraph agent."
        )
        debug_port = Prompt.ask(
            "[bold green]Debug port for the agent[/bold green]",
            default=str(available_debug_port())
        )
        server_port = Prompt.ask(
            "[bold green]Web server port for the agent[/bold green]",
            default=str(available_server_port())
        )
        author_name = Prompt.ask(
            "[bold green]Author of the agent (name)[/bold green]",
            default="AmcoFi"
        )
        author_email = Prompt.ask(
            "[bold green]Author of the agent (email)[/bold green]",
            default="amcofi@users.noreply.github.com"
        )
        console.print()

        configure_pyproject_toml(console, name, description, author_name, author_email)
        configure_vscode_tasks(console, debug_port, server_port)
        configure_vscode_launch(console, debug_port)
        configure_env(console, name)
        configure_langgraph(console, name)

        # A message that we're done
        console.print()
        console.print(Align.center(Text(
            "🤖 Agent configured successfully!",
            style="dim italic"
        )))
        console.print()
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Goodbye! 👋[/yellow]\n")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]An error occurred: {e}[/red]\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
