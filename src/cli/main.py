"""Command-line interface for Fin Analysis Agent."""

import asyncio
import sys
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from src.config import get_settings
from src.agent import create_fin_analysis_agent, get_thread_id

app = typer.Typer(
    name="fin-analysis-agent",
    help="上市公司深度调研分析智能体",
)
console = Console()


def print_welcome():
    """Print welcome message."""
    console.print(
        Panel.fit(
            "[bold blue]Fin Analysis Agent[/bold blue]\n"
            "上市公司深度调研分析智能体\n\n"
            "输入公司代码或名称开始分析\n"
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
            "  analyze <公司代码>  - 分析指定公司\n"
            "  search <关键词>     - 搜索公司\n"
            "  help               - 显示帮助\n"
            "  quit / exit        - 退出程序",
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
    启动交互式分析会话。
    """
    print_welcome()

    thread_id = get_thread_id(user_id)
    agent = create_fin_analysis_agent(user_id=user_id, user_name=user_name)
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

            # Process with agent
            console.print("[dim]正在分析...[/dim]")

            result = agent.invoke(
                {"messages": [{"role": "user", "content": user_input}]},
                config=config,
            )

            # Extract and display response
            last_message = result.get("messages", [])[-1] if result.get("messages") else None
            if last_message:
                console.print(f"\n[bold blue]Assistant[/bold blue]")
                console.print(Panel(last_message.content, border_style="blue"))

        except KeyboardInterrupt:
            console.print("\n[yellow]已中断，输入 'quit' 退出[/yellow]")
            continue
        except Exception as e:
            console.print(f"[red]错误: {e}[/red]")


@app.command()
def analyze(
    company_code: str = typer.Argument(..., help="上市公司代码"),
    user_id: str = typer.Option("cli-user", "--user", "-u", help="用户ID"),
    analysis_type: str = typer.Option("深度调研报告", "--type", "-t", help="分析类型"),
):
    """
    分析指定上市公司。
    """
    console.print(f"[bold]正在分析公司: {company_code}[/bold]")
    console.print(f"[dim]分析类型: {analysis_type}[/dim]")

    thread_id = get_thread_id(user_id)
    agent = create_fin_analysis_agent(user_id=user_id)
    config = {"configurable": {"thread_id": thread_id}}

    input_message = f"请对上市公司 {company_code} 进行{analysis_type}"

    with console.status("[bold green]分析中...[/bold green]"):
        result = agent.invoke(
            {"messages": [{"role": "user", "content": input_message}]},
            config=config,
        )

    last_message = result.get("messages", [])[-1] if result.get("messages") else None
    if last_message:
        console.print(Panel(last_message.content, title="分析结果", border_style="green"))


@app.command()
def search(
    query: str = typer.Argument(..., help="搜索关键词"),
):
    """
    搜索上市公司。
    """
    console.print(f"[bold]搜索: {query}[/bold]")
    # TODO: 实现实际的搜索逻辑
    console.print("[dim]搜索功能待实现[/dim]")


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
