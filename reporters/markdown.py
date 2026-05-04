"""Markdown 报告导出"""
import os
from datetime import datetime

import config


def format_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    elif n >= 1_000:
        return f"{n/1_000:.1f}K"
    return str(n)


def export_markdown(report: dict) -> str:
    """导出 Markdown 报告，返回文件路径"""
    os.makedirs(config.REPORTS_DIR, exist_ok=True)

    scan = report["scan"]
    stats = report["stats"]
    token_usage = stats["token_usage"]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"audit_report_{timestamp}.md"
    filepath = os.path.join(config.REPORTS_DIR, filename)

    content = f"""# CodePilot 审计报告

**生成时间:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## 概览

| 指标 | 值 |
|------|-----|
| 目标路径 | `{report['target']}` |
| 文件数 | {scan['total_files']} |
| 代码行数 | {scan['total_lines']} |
| 语言分布 | {scan['languages']} |
| 耗时 | {stats['elapsed_seconds']}s |
| Token 消耗 | {format_tokens(token_usage['total_tokens'])} |
| API 调用 | {token_usage['api_calls']} 次 |

---

## Scanner Agent - 结构分析

{report['scan']['analysis']}

---

## Security Agent - 安全审计

{report['security']}

---

## Quality Agent - 质量分析

{report['quality']}

---

## Deps Agent - 依赖分析

{report['deps']}

---

## Refactor Agent - 重构方案

{report['refactor']}

---

## Test Agent - 测试生成

{report['tests']}

---

*报告由 CodePilot 多 Agent 系统自动生成*
"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return filepath
