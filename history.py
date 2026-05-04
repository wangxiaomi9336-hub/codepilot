"""审计历史记录管理"""
import json
import os
from datetime import datetime

import config
from rich.console import Console
from rich.table import Table
from rich import box

console = Console()


class AuditHistory:
    def __init__(self):
        os.makedirs(config.HISTORY_DIR, exist_ok=True)
        self.index_file = os.path.join(config.HISTORY_DIR, "index.json")
        self._index = self._load_index()

    def _load_index(self) -> list:
        if os.path.exists(self.index_file):
            with open(self.index_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def _save_index(self):
        with open(self.index_file, "w", encoding="utf-8") as f:
            json.dump(self._index, f, ensure_ascii=False, indent=2)

    def save(self, report: dict) -> str:
        """保存审计报告，返回报告 ID"""
        report_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = os.path.join(config.HISTORY_DIR, f"{report_id}.json")

        summary = {
            "id": report_id,
            "target": report["target"],
            "timestamp": datetime.now().isoformat(),
            "files": report["scan"]["total_files"],
            "lines": report["scan"]["total_lines"],
            "tokens": report["stats"]["token_usage"]["total_tokens"],
            "elapsed": report["stats"]["elapsed_seconds"],
        }

        self._index.append(summary)
        self._save_index()

        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        return report_id

    def list(self, limit: int = 10) -> list:
        """列出最近的审计记录"""
        return list(reversed(self._index[-limit:]))

    def get(self, report_id: str) -> dict | None:
        """获取指定审计报告"""
        report_file = os.path.join(config.HISTORY_DIR, f"{report_id}.json")
        if os.path.exists(report_file):
            with open(report_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return None


def render_history(limit: int = 10):
    """渲染历史记录表格"""
    history = AuditHistory()
    records = history.list(limit)

    if not records:
        console.print("[dim]暂无审计记录[/dim]")
        return

    table = Table(title="审计历史记录", box=box.ROUNDED)
    table.add_column("ID", style="cyan")
    table.add_column("目标路径")
    table.add_column("文件数", justify="right")
    table.add_column("代码行数", justify="right")
    table.add_column("Token 消耗", justify="right", style="green")
    table.add_column("耗时", justify="right")
    table.add_column("时间")

    for r in records:
        tokens = r.get("tokens", 0)
        token_str = f"{tokens/1_000_000:.1f}M" if tokens >= 1_000_000 else f"{tokens/1_000:.1f}K" if tokens >= 1_000 else str(tokens)
        table.add_row(
            r["id"],
            r["target"][-40:],
            str(r.get("files", "-")),
            str(r.get("lines", "-")),
            token_str,
            f"{r.get('elapsed', '-')}s",
            r.get("timestamp", "-")[:19],
        )

    console.print(table)
