"""Command-line interface for Universal Agent with streaming support."""

import logging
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
from src.utils import setup_logging
from src.utils.constants import NODE_DISPLAY_MAP, build_analysis_request

# Setup logging
setup_logging(level="INFO")
logger = logging.getLogger(__name__)

app = typer.Typer(
    name="universal-agent",
    help="通用智能体 - 基于 Deep Agents，支持多智能体协作和动态技能加载",
)
console = Console()


def print_welcome():
    """Print welcome message."""
    console.print(
        Panel.fit(
            "[bold blue]Universal Agent[/bold blue]\n"
            "通用智能体 - 基于 Deep Agents\n\n"
            "支持多维度深度调研分析:\n"
            "- 财务报表分析\n"
            "- 附注分析\n"
            "- 企业图谱分析\n"
            "- 管理层讨论分析\n"
            "- 产业链分析\n\n"
            "输入问题开始对话\n"
            "输入 'skills' 查看可用技能\n"
            "输入 'subagents' 查看子智能体\n"
            "输入 'quit' 退出",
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
            "  subagents          - 查看可用子智能体\n"
            "  clear              - 清除会话历史，开始新对话\n"
            "  help               - 显示帮助\n"
            "  quit / exit        - 退出程序\n\n"
            "[bold]示例问题:[/bold]\n"
            "  分析平安银行的财务状况\n"
            "  生成万科A的深度调研报告\n"
            "  分析000001的产业链位置",
            title="帮助",
            border_style="green",
        )
    )


def print_subagents():
    """Print available subagents."""
    from src.agent.subagents import get_all_subagents

    table = Table(title="可用子智能体")
    table.add_column("名称", style="cyan")
    table.add_column("工具数", style="yellow")
    table.add_column("描述", style="green")

    for sub in get_all_subagents():
        desc = sub["description"].split("。")[0][:50] + "..."
        table.add_row(sub["name"], str(len(sub["tools"])), desc)

    console.print(table)


def stream_and_display(agent, message: str, thread_id: str):
    """Stream agent response with real-time display."""
    from src.agent.main_agent import _sanitize_text

    logger.info(f"Starting stream for thread: {thread_id}")
    config = {"configurable": {"thread_id": thread_id}}

    # Sanitize input message to prevent encoding issues
    message = _sanitize_text(message)

    current_node = None
    full_response = ""

    def safe_print(text: str):
        """Safely print text, handling surrogate characters."""
        try:
            # Encode with surrogatepass to handle invalid surrogates, then decode
            safe_text = text.encode('utf-8', errors='surrogatepass').decode('utf-8', errors='replace')
            print(safe_text, end="", flush=True)
        except Exception:
            # Fallback: replace problematic characters
            print(text.encode('utf-8', errors='replace').decode('utf-8'), end="", flush=True)

    try:
        for chunk in agent.stream(
            {"messages": [{"role": "user", "content": message}]},
            config=config,
            stream_mode=["messages", "updates"],
            version="v2",
        ):
            chunk_type = chunk.get("type")
            logger.debug(f"Received chunk type: {chunk_type}")

            if chunk_type == "messages":
                # Handle messages - data is a tuple (message_chunk, metadata)
                data = chunk.get("data")
                if isinstance(data, tuple) and len(data) >= 2:
                    message_chunk, metadata = data[0], data[1]
                    if hasattr(message_chunk, "content") and message_chunk.content:
                        content = message_chunk.content
                        safe_print(content)
                        full_response += content
                elif hasattr(data, "content"):
                    # Data might be the message directly
                    content = data.content
                    safe_print(content)
                    full_response += content

            elif chunk_type == "updates":
                # Handle updates - data is a dict
                data = chunk.get("data")
                if isinstance(data, dict):
                    for node_name, state in data.items():
                        if node_name and node_name != current_node:
                            current_node = node_name
                            node_display = NODE_DISPLAY_MAP.get(node_name, node_name)
                            console.print()  # New line
                            console.print(f"[dim]► [{node_display}][/dim]", style="dim")
                elif data is not None:
                    # Handle other data formats (like Overwrite object)
                    logger.debug(f"Update data type: {type(data).__name__}")

        # Get final state
        final_state = agent.get_state(config)
        messages = final_state.values.get("messages", [])
        if messages:
            last_message = messages[-1]
            # If we haven't displayed anything yet, show final message
            if not full_response and hasattr(last_message, "content"):
                content = last_message.content
                safe_content = _sanitize_text(content)
                console.print(Panel(safe_content, border_style="blue"))

        logger.info("Stream completed successfully")

    except KeyboardInterrupt:
        console.print("\n[yellow]已中断[/yellow]")
        logger.info("Stream interrupted by user")
    except UnicodeEncodeError as e:
        console.print(f"\n[red]编码错误: 对话历史包含无效字符[/red]")
        console.print("[yellow]请输入 'clear' 清除会话历史后重试[/yellow]")
        logger.error(f"UnicodeEncodeError: {e}")
    except Exception as e:
        console.print(f"\n[red]错误: {e}[/red]")
        logger.exception(f"Stream error: {e}")


@app.command()
def interactive(
    user_id: str = typer.Option("cli-user", "--user", "-u", help="用户ID"),
    user_name: Optional[str] = typer.Option(None, "--name", "-n", help="用户名"),
    debug: bool = typer.Option(False, "--debug", help="启用调试模式"),
):
    """
    启动交互式会话。
    """
    if debug:
        setup_logging(level="DEBUG")
        logger.debug("Debug mode enabled")

    print_welcome()

    # Create shared checkpointer and store
    checkpointer = InMemorySaver()
    store = InMemoryStore()

    # Session counter for generating unique thread IDs when clearing
    session_counter = 0

    def get_current_thread_id():
        return f"{user_id}-session-{session_counter}"

    logger.info(f"Starting interactive session for user: {user_id}")

    # Create agent (skills disabled by default due to SkillsMiddleware issue)
    try:
        agent = create_universal_agent(
            user_id=user_id,
            user_name=user_name,
            checkpointer=checkpointer,
            store=store,
            enable_skills=False,  # Skills disabled
        )
    except Exception as e:
        console.print(f"[red]创建智能体失败: {e}[/red]")
        logger.exception("Failed to create agent")
        raise typer.Exit(1)

    while True:
        try:
            user_input = Prompt.ask("\n[bold green]You[/bold green]").strip()

            if not user_input:
                continue

            if user_input.lower() in ["quit", "exit", "q"]:
                console.print("[yellow]再见！[/yellow]")
                logger.info("User exited interactive session")
                break

            if user_input.lower() == "help":
                print_help()
                continue

            if user_input.lower() == "clear":
                session_counter += 1
                console.print("[green]会话已清除，开始新对话[/green]")
                logger.info(f"Session cleared, new thread_id: {get_current_thread_id()}")
                continue

            if user_input.lower() == "skills":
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
                continue

            if user_input.lower() == "subagents":
                print_subagents()
                continue

            # Process with streaming
            console.print(f"\n[bold blue]Assistant[/bold blue]")
            stream_and_display(agent, user_input, get_current_thread_id())

        except KeyboardInterrupt:
            console.print("\n[yellow]已中断，输入 'quit' 退出[/yellow]")
            continue
        except Exception as e:
            console.print(f"[red]错误: {e}[/red]")
            logger.exception(f"Error in interactive loop: {e}")


@app.command()
def analyze(
    company_code: str = typer.Argument(..., help="上市公司代码"),
    user_id: str = typer.Option("cli-user", "--user", "-u", help="用户ID"),
    dimensions: Optional[str] = typer.Option(
        None, "--dims", "-d",
        help="分析维度，逗号分隔，如: financial,notes,graph,management,industry"
    ),
):
    """
    分析指定上市公司。
    """
    console.print(f"[bold]分析公司: {company_code}[/bold]")

    checkpointer = InMemorySaver()
    store = InMemoryStore()
    thread_id = get_thread_id(user_id)

    agent = create_universal_agent(
        user_id=user_id,
        checkpointer=checkpointer,
        store=store,
    )

    # Build analysis request
    request = build_analysis_request(company_code, dimensions)

    # Stream response
    console.print(f"\n[bold blue]Assistant[/bold blue]")
    stream_and_display(agent, request, thread_id)


@app.command()
def skills():
    """列出所有可用技能。"""
    from pathlib import Path

    skills_dir = Path("./skills")
    if not skills_dir.exists():
        console.print("[yellow]技能目录不存在[/yellow]")
        return

    skills_list = []
    for skill_path in skills_dir.iterdir():
        if skill_path.is_dir() and (skill_path / "SKILL.md").exists():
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
            skills_list.append((skill_path.name, description))

    if not skills_list:
        console.print("[yellow]没有找到可用的技能[/yellow]")
        return

    table = Table(title="可用技能")
    table.add_column("技能名称", style="cyan")
    table.add_column("描述", style="green")

    for name, desc in skills_list:
        table.add_row(name, desc or "无描述")

    console.print(table)


@app.command()
def subagents():
    """列出所有可用子智能体。"""
    print_subagents()


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="服务地址"),
    port: int = typer.Option(8000, "--port", "-p", help="服务端口"),
    reload: bool = typer.Option(False, "--reload", help="开发模式热重载"),
):
    """启动API服务。"""
    import uvicorn

    console.print(f"[bold green]启动API服务: http://{host}:{port}[/bold green]")
    logger.info(f"Starting API server on {host}:{port}")
    uvicorn.run("src.api.main:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    app()
