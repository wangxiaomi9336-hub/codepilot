"""HTML 报告导出"""
import os
from datetime import datetime

import config


def format_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    elif n >= 1_000:
        return f"{n/1_000:.1f}K"
    return str(n)


def export_html(report: dict) -> str:
    """导出 HTML 报告，返回文件路径"""
    os.makedirs(config.REPORTS_DIR, exist_ok=True)

    scan = report["scan"]
    stats = report["stats"]
    token_usage = stats["token_usage"]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"audit_report_{timestamp}.html"
    filepath = os.path.join(config.REPORTS_DIR, filename)

    def md_to_html(text: str) -> str:
        """简单 Markdown 转 HTML"""
        import re
        text = re.sub(r'^### (.+)$', r'<h3>\1</h3>', text, flags=re.MULTILINE)
        text = re.sub(r'^## (.+)$', r'<h2>\1</h2>', text, flags=re.MULTILINE)
        text = re.sub(r'^# (.+)$', r'<h1>\1</h1>', text, flags=re.MULTILINE)
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'`(.+?)`', r'<code>\1</code>', text)
        text = re.sub(r'^- (.+)$', r'<li>\1</li>', text, flags=re.MULTILINE)
        text = re.sub(r'((?:<li>.*</li>\n?)+)', r'<ul>\1</ul>', text)
        text = re.sub(r'\n\n', r'</p><p>', text)
        return f'<p>{text}</p>'

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CodePilot 审计报告</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0d1117; color: #c9d1d9; padding: 2rem; }}
  .container {{ max-width: 1000px; margin: 0 auto; }}
  h1 {{ color: #58a6ff; margin-bottom: 1rem; }}
  h2 {{ color: #79c0ff; margin: 1.5rem 0 0.5rem; border-bottom: 1px solid #21262d; padding-bottom: 0.5rem; }}
  h3 {{ color: #d2a8ff; margin: 1rem 0 0.3rem; }}
  .overview {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin: 1rem 0; }}
  .stat-card {{ background: #161b22; border: 1px solid #21262d; border-radius: 8px; padding: 1rem; }}
  .stat-card .label {{ color: #8b949e; font-size: 0.85rem; }}
  .stat-card .value {{ color: #58a6ff; font-size: 1.5rem; font-weight: bold; }}
  .section {{ background: #161b22; border: 1px solid #21262d; border-radius: 8px; padding: 1.5rem; margin: 1rem 0; }}
  pre {{ background: #0d1117; border: 1px solid #21262d; border-radius: 4px; padding: 1rem; overflow-x: auto; }}
  code {{ color: #f0883e; font-family: 'Fira Code', monospace; }}
  ul {{ padding-left: 1.5rem; }}
  li {{ margin: 0.3rem 0; }}
  .footer {{ text-align: center; color: #484f58; margin-top: 2rem; font-size: 0.85rem; }}
</style>
</head>
<body>
<div class="container">
  <h1>CodePilot 审计报告</h1>
  <p style="color:#8b949e">生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>

  <div class="overview">
    <div class="stat-card"><div class="label">文件数</div><div class="value">{scan['total_files']}</div></div>
    <div class="stat-card"><div class="label">代码行</div><div class="value">{scan['total_lines']:,}</div></div>
    <div class="stat-card"><div class="label">Token 消耗</div><div class="value">{format_tokens(token_usage['total_tokens'])}</div></div>
    <div class="stat-card"><div class="label">API 调用</div><div class="value">{token_usage['api_calls']}</div></div>
    <div class="stat-card"><div class="label">耗时</div><div class="value">{stats['elapsed_seconds']}s</div></div>
  </div>

  <div class="section">
    <h2>Scanner Agent - 结构分析</h2>
    {md_to_html(report['scan']['analysis'])}
  </div>

  <div class="section">
    <h2>Security Agent - 安全审计</h2>
    {md_to_html(report['security'])}
  </div>

  <div class="section">
    <h2>Quality Agent - 质量分析</h2>
    {md_to_html(report['quality'])}
  </div>

  <div class="section">
    <h2>Deps Agent - 依赖分析</h2>
    {md_to_html(report['deps'])}
  </div>

  <div class="section">
    <h2>Refactor Agent - 重构方案</h2>
    {md_to_html(report['refactor'])}
  </div>

  <div class="section">
    <h2>Test Agent - 测试生成</h2>
    {md_to_html(report['tests'])}
  </div>

  <div class="footer">CodePilot 多 Agent 系统自动生成</div>
</div>
</body>
</html>"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    return filepath
