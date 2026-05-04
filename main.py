"""CodePilot - AI 多 Agent 代码质量审计系统"""
import argparse
import sys
import os
import io

# Windows 终端 UTF-8 支持
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# 确保项目根目录在 path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def cmd_audit(args):
    """运行审计"""
    from orchestrator import Orchestrator
    from reporters.console import render_report
    from reporters.markdown import export_markdown
    from reporters.html import export_html
    from history import AuditHistory

    orch = Orchestrator(verbose=not args.quiet)
    report = orch.run_audit(args.path)

    if not args.quiet:
        render_report(report)

    # 保存历史
    history = AuditHistory()
    report_id = history.save(report)
    print(f"\n审计记录已保存: {report_id}")

    # 导出报告
    if args.format in ("md", "all"):
        md_path = export_markdown(report)
        print(f"Markdown 报告: {md_path}")

    if args.format in ("html", "all"):
        html_path = export_html(report)
        print(f"HTML 报告: {html_path}")


def cmd_stats(args):
    """显示 Token 统计"""
    from dashboard import render_dashboard

    if args.simulate:
        from team.usage_simulator import simulate_team_usage
        result = simulate_team_usage(days=args.simulate_days)
        print(f"已生成 {result['days']} 天模拟数据:")
        print(f"  总 Token: {result['total_tokens']:,}")
        print(f"  总调用: {result['total_calls']}")
        print(f"  日均 Token: {result['avg_daily_tokens']:,}")
        print()

        # 重新加载 tracker 以读取新生成的数据
        from utils.token_tracker import TokenTracker
        import utils.token_tracker
        utils.token_tracker.tracker = TokenTracker()
        import dashboard
        dashboard.tracker = utils.token_tracker.tracker

    render_dashboard()


def cmd_history(args):
    """显示审计历史"""
    from history import render_history
    render_history(limit=args.limit)


def cmd_report(args):
    """查看指定审计报告"""
    from history import AuditHistory
    from reporters.console import render_report

    history = AuditHistory()
    report = history.get(args.id)
    if report:
        render_report(report)
    else:
        print(f"未找到审计记录: {args.id}")


def cmd_workspace(args):
    """管理工作区"""
    from team.workspace import Workspace

    ws = Workspace()

    if args.action == "add":
        ws.add_project(args.name, os.path.abspath(args.path))
        print(f"已添加项目: {args.name} -> {args.path}")
    elif args.action == "remove":
        ws.remove_project(os.path.abspath(args.path))
        print(f"已移除项目: {args.path}")
    elif args.action == "list":
        projects = ws.list_projects()
        if not projects:
            print("工作区为空")
        else:
            print("\n工作区项目:")
            for p in projects:
                print(f"  {p['name']}: {p['path']}")
            print()


def main():
    parser = argparse.ArgumentParser(
        description="CodePilot - AI 多 Agent 代码质量审计系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # audit 命令
    p_audit = subparsers.add_parser("audit", help="审计代码库")
    p_audit.add_argument("path", help="目标代码路径")
    p_audit.add_argument("--format", choices=["md", "html", "all", "none"], default="all",
                         help="报告格式 (默认: all)")
    p_audit.add_argument("--quiet", "-q", action="store_true", help="静默模式")
    p_audit.set_defaults(func=cmd_audit)

    # stats 命令
    p_stats = subparsers.add_parser("stats", help="Token 统计面板")
    p_stats.add_argument("--simulate", action="store_true", help="生成模拟数据")
    p_stats.add_argument("--simulate-days", type=int, default=7, help="模拟天数 (默认: 7)")
    p_stats.set_defaults(func=cmd_stats)

    # history 命令
    p_history = subparsers.add_parser("history", help="审计历史记录")
    p_history.add_argument("--limit", type=int, default=10, help="显示条数 (默认: 10)")
    p_history.set_defaults(func=cmd_history)

    # report 命令
    p_report = subparsers.add_parser("report", help="查看审计报告")
    p_report.add_argument("id", help="审计记录 ID")
    p_report.set_defaults(func=cmd_report)

    # workspace 命令
    p_ws = subparsers.add_parser("workspace", help="管理工作区")
    p_ws.add_argument("action", choices=["add", "remove", "list"], help="操作")
    p_ws.add_argument("--name", help="项目名称")
    p_ws.add_argument("--path", help="项目路径")
    p_ws.set_defaults(func=cmd_workspace)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    args.func(args)


if __name__ == "__main__":
    main()
