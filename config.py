"""CodePilot 配置"""
import os

# API 配置 - 支持 DeepSeek 和 Anthropic
API_PROVIDER = os.environ.get("CODEPILOT_PROVIDER", "deepseek")  # deepseek 或 anthropic

# DeepSeek 配置
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.environ.get("CODEPILOT_MODEL", "deepseek-chat")

# Anthropic 配置
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.environ.get("CODEPILOT_MODEL", "claude-sonnet-4-20250514")

# 通用配置
MAX_TOKENS = int(os.environ.get("CODEPILOT_MAX_TOKENS", "4096"))

# 审计配置
MAX_FILE_SIZE = 100 * 1024  # 100KB
IGNORED_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv",
    "dist", "build", ".next", ".nuxt", "target", "vendor",
    ".idea", ".vscode", ".claude",
}
IGNORED_EXTENSIONS = {
    ".pyc", ".pyo", ".so", ".dll", ".exe", ".bin",
    ".jpg", ".jpeg", ".png", ".gif", ".ico", ".svg",
    ".mp3", ".mp4", ".avi", ".mov",
    ".zip", ".tar", ".gz", ".rar",
    ".woff", ".woff2", ".ttf", ".eot",
}

# 报告配置
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "reports")
HISTORY_DIR = os.path.join(os.path.dirname(__file__), ".history")
DATA_DIR = os.path.join(os.path.dirname(__file__), ".data")

# Token 统计
TOKEN_STATS_FILE = os.path.join(DATA_DIR, "token_stats.json")
