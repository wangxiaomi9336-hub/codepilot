"""Token 统计面板 - rich 可视化"""
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich.text import Text
from rich import box

from utils.token_tracker import tracker


console = Console()


def format_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    elif n >= 1_000:
        return f"{n/1_000:.1f}K"
    return str(n)


def render_session_stats():
    """渲染当前会话统计"""
    stats = tracker.get_session_stats()

    table = Table(title="当前会话", box=box.ROUNDED, show_header=False)
    table.add_column("指标", style="cyan", width=20)
    table.add_column("值", style="green", width=15)

    table.add_row("总 Token 消耗", format_tokens(stats["total_tokens"]))
    table.add_row("输入 Token", format_tokens(stats["input_tokens"]))
    table.add_row("输出 Token", format_tokens(stats["output_tokens"]))
    table.add_row("缓存读取", format_tokens(stats["cache_read"]))
    table.add_row("缓存创建", format_tokens(stats["cache_create"]))
    table.add_row("API 调用次数", str(stats["api_calls"]))
    table.add_row("耗时", f"{stats['elapsed_seconds']}s")

    console.print(table)


def render_daily_stats(days: int = 7):
    """渲染每日统计"""
    daily = tracker.get_daily_stats(days)

    table = Table(title=f"最近 {days} 天 Token 消耗", box=box.ROUNDED)
    table.add_column("日期", style="cyan")
    table.add_column("输入", justify="right")
    table.add_column("输出", justify="right")
    table.add_column("总计", justify="right", style="green")
    table.add_column("调用次数", justify="right")
    table.add_column("消耗图", width=20)

    max_total = max((d["total"] for d in daily), default=1) or 1

    for day in daily:
        bar_len = int((day["total"] / max_total) * 15) if day["total"] > 0 else 0
        bar = "█" * bar_len + "░" * (15 - bar_len)
        table.add_row(
            day["date"],
            format_tokens(day["input"]),
            format_tokens(day["output"]),
            format_tokens(day["total"]),
            str(day["calls"]),
            f"[green]{bar}[/green]" if day["total"] > 0 else f"[dim]{bar}[/dim]",
        )

    console.print(table)


def render_agent_stats():
    """渲染 Agent 统计"""
    agent_stats = tracker.get_agent_stats()

    if not agent_stats:
        console.print("[dim]暂无 Agent 统计数据[/dim]")
        return

    table = Table(title="Agent Token 消耗", box=box.ROUNDED)
    table.add_column("Agent", style="cyan")
    table.add_column("总 Token", justify="right", style="green")
    table.add_column("调用次数", justify="right")
    table.add_column("平均/次", justify="right")

    for name, stats in sorted(agent_stats.items(), key=lambda x: x[1]["total"], reverse=True):
        avg = stats["total"] // stats["calls"] if stats["calls"] > 0 else 0
        table.add_row(name, format_tokens(stats["total"]), str(stats["calls"]), format_tokens(avg))

    console.print(table)


def render_total_stats():
    """渲染总统计"""
    stats = tracker.get_total_stats()

    panel_content = (
        f"[cyan]总 Token:[/cyan] [green]{format_tokens(stats['total_tokens'])}[/green]  "
        f"[cyan]总调用:[/cyan] [green]{stats['total_calls']}[/green]  "
        f"[cyan]活跃天数:[/cyan] [green]{stats['active_days']}[/green]\n"
        f"[cyan]输入:[/cyan] {format_tokens(stats['total_input'])}  "
        f"[cyan]输出:[/cyan] {format_tokens(stats['total_output'])}"
    )

    console.print(Panel(panel_content, title="总览", box=box.ROUNDED))


def render_dashboard():
    """渲染完整面板"""
    console.print("\n[bold cyan]CodePilot Token 统计面板[/bold cyan]\n")
    render_total_stats()
    console.print()
    render_session_stats()
    console.print()
    render_daily_stats()
    console.print()
    render_agent_stats()
    console.print()
