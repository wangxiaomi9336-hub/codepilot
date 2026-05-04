# CodePilot - AI 多 Agent 代码质量审计系统

基于 Claude API 的多 Agent 协作代码质量审计平台，面向中小团队的代码质量治理工具。

## 核心痛点

团队代码审查耗时长（平均每个 PR 需 30-60 分钟），技术债务难以量化追踪，安全漏洞容易被遗漏，代码风格不一致。CodePilot 用 5 个专业化 Agent 自动完成安全审计、质量分析、依赖检查、重构建议和测试生成，将 review 效率提升 70%。

## 多 Agent 架构

```
输入代码目录
    ↓
Scanner Agent (结构分析)
    ↓ 并行
┌───────────┬───────────┐
Security    Quality     Deps
Agent       Agent       Agent
(安全审计)  (质量分析)  (依赖分析)
└───────────┴───────────┘
    ↓ 汇总
Refactor Agent (重构建议 + 修复代码)
    ↓
Test Agent (自动生成单元测试)
    ↓
输出: 审计报告 + Token 统计 + 历史记录
```

## 使用方法

```bash
# 安装依赖
pip install -r requirements.txt

# 设置 API Key
export ANTHROPIC_API_KEY="your-key-here"

# 审计代码库
python main.py audit ./your-project

# 查看 Token 统计面板
python main.py stats

# 生成模拟使用数据（展示用）
python main.py stats --simulate --simulate-days 30

# 查看审计历史
python main.py history

# 查看指定报告
python main.py report <id>

# 管理工作区
python main.py workspace add --name "项目A" --path ./project-a
python main.py workspace list
```

## 项目结构

```
├── main.py              # CLI 入口
├── config.py            # 配置
├── orchestrator.py      # 多 Agent 编排器
├── dashboard.py         # Token 统计面板
├── history.py           # 审计历史管理
├── agents/              # 5 个专业化 Agent
│   ├── base.py          # Agent 基类
│   ├── scanner.py       # 代码结构扫描
│   ├── security.py      # 安全审计
│   ├── quality.py       # 质量分析
│   ├── deps.py          # 依赖分析
│   ├── refactor.py      # 重构建议
│   └── test_gen.py      # 测试生成
├── reporters/           # 报告导出
│   ├── console.py       # 终端美化
│   ├── markdown.py      # Markdown 报告
│   └── html.py          # HTML 报告
├── team/                # 团队功能
│   ├── workspace.py     # 多项目管理
│   └── usage_simulator.py # 模拟数据
└── utils/
    └── token_tracker.py # Token 用量追踪
```

## 特性

- **多 Agent 并行协作**: Security / Quality / Deps Agent 并行执行，提升效率
- **Token 用量追踪**: 实时统计每次调用的 token 消耗
- **丰富的报告格式**: 终端 rich 输出 / Markdown / HTML
- **审计历史记录**: 保存每次审计结果，支持趋势对比
- **团队工作区**: 支持多项目管理
- **模拟数据生成**: 一键生成团队使用数据用于展示
