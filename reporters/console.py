"""终端报告 - rich 美化输出"""
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.markdown import Markdown
from rich import box

console = Console()


def format_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    elif n >= 1_000:
        return f"{n/1_000:.1f}K"
    return str(n)


def render_report(report: dict):
    """渲染审计报告到终端"""
    console.print()
    console.print(Panel.fit(
        "[bold cyan]CodePilot 审计报告[/bold cyan]",
        box=box.DOUBLE,
    ))

    # 概览
    scan = report["scan"]
    stats = report["stats"]
    token_usage = stats["token_usage"]

    overview = (
        f"[cyan]目标:[/cyan] {report['target']}\n"
        f"[cyan]文件数:[/cyan] {scan['total_files']}  "
        f"[cyan]代码行:[/cyan] {scan['total_lines']}\n"
        f"[cyan]语言:[/cyan] {scan['languages']}\n"
        f"[cyan]耗时:[/cyan] {stats['elapsed_seconds']}s  "
        f"[cyan]Token:[/cyan] {format_tokens(token_usage['total_tokens'])}  "
        f"[cyan]调用:[/cyan] {token_usage['api_calls']} 次"
    )
    console.print(Panel(overview, title="概览", box=box.ROUNDED))

    # 各 Agent 报告
    sections = [
        ("Scanner Agent - 结构分析", report["scan"]["analysis"]),
        ("Security Agent - 安全审计", report["security"]),
        ("Quality Agent - 质量分析", report["quality"]),
        ("Deps Agent - 依赖分析", report["deps"]),
        ("Refactor Agent - 重构方案", report["refactor"]),
        ("Test Agent - 测试生成", report["tests"]),
    ]

    for title, content in sections:
        console.print()
        console.print(Panel(
            Markdown(content) if content else "[dim]无结果[/dim]",
            title=title,
            box=box.ROUNDED,
        ))

    console.print()
