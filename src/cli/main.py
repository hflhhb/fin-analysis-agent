"""Command-line interface for Universal Agent."""

from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from src.config import get_settings
from src.agent import create_universal_agent, get_thread_id

app = typer.Typer(
    name="universal-agent",
    help="通用智能体 - 基于 Deep Agents，支持动态技能加载",
)
console = Console()


def print_welcome():
    """Print welcome message."""
    console.print(
        Panel.fit(
            "[bold blue]Universal Agent[/bold blue]\n"
            "通用智能体 - 基于 Deep Agents\n\n"
            "输入问题开始对话\n"
            "输入 'skills' 查看可用技能\n"
            "输入 'quit' 或 'exit' 退出",
            title="欢迎",
            border_style="blue",
        )
    )


def print_help():
    """Print help message."""
    console.print(
        Panel(
            "[bold]可用命令:[/bold]\n"
            "  skills             - 查看可用技能\n"
            "  help               - 显示帮助\n"
            "  quit / exit        - 退出程序\n\n"
            "[bold]提示:[/bold]\n"
            "  智能体会根据问题自动加载相关技能",
            title="帮助",
            border_style="green",
        )
    )


@app.command()
def interactive(
    user_id: str = typer.Option("cli-user", "--user", "-u", help="用户ID"),
    user_name: Optional[str] = typer.Option(None, "--name", "-n", help="用户名"),
):
    """
    启动交互式会话。
    """
    print_welcome()

    # Create shared checkpointer and store
    checkpointer = InMemorySaver()
    store = InMemoryStore()
    thread_id = get_thread_id(user_id)

    # Create agent
    agent = create_universal_agent(
        user_id=user_id,
        user_name=user_name,
        checkpointer=checkpointer,
        store=store,
    )

    config = {"configurable": {"thread_id": thread_id}}

    while True:
        try:
            user_input = Prompt.ask("\n[bold green]You[/bold green]").strip()

            if not user_input:
                continue

            if user_input.lower() in ["quit", "exit", "q"]:
                console.print("[yellow]再见！[/yellow]")
                break

            if user_input.lower() == "help":
                print_help()
                continue

            if user_input.lower() == "skills":
                # List skills
                from pathlib import Path
                skills_dir = Path("./skills")
                if skills_dir.exists():
                    skills = [
                        p.name for p in skills_dir.iterdir()
                        if p.is_dir() and (p / "SKILL.md").exists()
                    ]
                    if skills:
                        console.print(f"\n[bold blue]可用技能:[/bold blue]")
                        for skill in skills:
                            console.print(f"  - {skill}")
                    else:
                        console.print("[yellow]没有找到技能[/yellow]")
                else:
                    console.print("[yellow]技能目录不存在[/yellow]")
                continue

            # Process with agent
            console.print("[dim]思考中...[/dim]")

            result = agent.invoke(
                {"messages": [{"role": "user", "content": user_input}]},
                config=config,
            )

            # Extract and display response
            messages = result.get("messages", [])
            if messages:
                last_message = messages[-1]
                console.print(f"\n[bold blue]Assistant[/bold blue]")
                if hasattr(last_message, "content"):
                    console.print(Panel(last_message.content, border_style="blue"))
                else:
                    console.print(Panel(str(last_message), border_style="blue"))

        except KeyboardInterrupt:
            console.print("\n[yellow]已中断，输入 'quit' 退出[/yellow]")
            continue
        except Exception as e:
            console.print(f"[red]错误: {e}[/red]")
            import traceback
            traceback.print_exc()


@app.command()
def ask(
    question: str = typer.Argument(..., help="问题或请求"),
    user_id: str = typer.Option("cli-user", "--user", "-u", help="用户ID"),
):
    """
    向智能体提问。
    """
    console.print(f"[bold]问题: {question}[/bold]")

    checkpointer = InMemorySaver()
    store = InMemoryStore()
    thread_id = get_thread_id(user_id)

    agent = create_universal_agent(
        user_id=user_id,
        checkpointer=checkpointer,
        store=store,
    )

    config = {"configurable": {"thread_id": thread_id}}

    with console.status("[bold green]思考中...[/bold green]"):
        result = agent.invoke(
            {"messages": [{"role": "user", "content": question}]},
            config=config,
        )

    messages = result.get("messages", [])
    if messages:
        last_message = messages[-1]
        if hasattr(last_message, "content"):
            console.print(Panel(last_message.content, title="回答", border_style="green"))
        else:
            console.print(Panel(str(last_message), title="回答", border_style="green"))


@app.command()
def skills():
    """
    列出所有可用技能。
    """
    from pathlib import Path

    skills_dir = Path("./skills")
    if not skills_dir.exists():
        console.print("[yellow]技能目录不存在[/yellow]")
        return

    skills = []
    for skill_path in skills_dir.iterdir():
        if skill_path.is_dir() and (skill_path / "SKILL.md").exists():
            # Parse frontmatter for description
            content = (skill_path / "SKILL.md").read_text(encoding="utf-8")
            description = ""
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    frontmatter = parts[1].strip()
                    for line in frontmatter.split("\n"):
                        if line.startswith("description:"):
                            description = line.split(":", 1)[1].strip()
                            break
            skills.append((skill_path.name, description))

    if not skills:
        console.print("[yellow]没有找到可用的技能[/yellow]")
        return

    table = Table(title="可用技能")
    table.add_column("技能名称", style="cyan")
    table.add_column("描述", style="green")

    for name, desc in skills:
        table.add_row(name, desc or "无描述")

    console.print(table)


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="服务地址"),
    port: int = typer.Option(8000, "--port", "-p", help="服务端口"),
    reload: bool = typer.Option(False, "--reload", help="开发模式热重载"),
):
    """
    启动API服务。
    """
    import uvicorn

    console.print(f"[bold green]启动API服务: http://{host}:{port}[/bold green]")
    uvicorn.run("src.api.main:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    app()
