"""Scanner Agent - 代码结构扫描"""
import os
from pathlib import Path
from agents.base import BaseAgent
import config


class ScannerAgent(BaseAgent):
    name = "scanner"
    description = "代码结构扫描 Agent"

    def scan_directory(self, target_path: str) -> dict:
        """扫描目录结构，收集元信息"""
        files_info = []
        languages = {}
        total_lines = 0

        for root, dirs, files in os.walk(target_path):
            dirs[:] = [d for d in dirs if d not in config.IGNORED_DIRS]
            for fname in files:
                ext = Path(fname).suffix.lower()
                if ext in config.IGNORED_EXTENSIONS:
                    continue
                fpath = os.path.join(root, fname)
                try:
                    size = os.path.getsize(fpath)
                    if size > config.MAX_FILE_SIZE:
                        continue
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        lines = f.readlines()
                    rel_path = os.path.relpath(fpath, target_path)
                    lang = self._detect_language(ext)
                    files_info.append({
                        "path": rel_path,
                        "ext": ext,
                        "lines": len(lines),
                        "language": lang,
                        "size": size,
                    })
                    languages[lang] = languages.get(lang, 0) + 1
                    total_lines += len(lines)
                except (OSError, UnicodeDecodeError):
                    continue

        return {
            "files": files_info,
            "total_files": len(files_info),
            "total_lines": total_lines,
            "languages": languages,
        }

    def analyze(self, target_path: str, scan_result: dict) -> str:
        """用 AI 分析代码结构"""
        file_summary = "\n".join(
            f"  {f['path']} ({f['language']}, {f['lines']} lines)"
            for f in scan_result["files"][:100]
        )

        prompt = f"""分析以下代码库结构：

目标路径: {target_path}
总文件数: {scan_result['total_files']}
总代码行数: {scan_result['total_lines']}
语言分布: {scan_result['languages']}

文件列表（前100个）:
{file_summary}

请分析：
1. 项目类型和主要框架
2. 代码组织结构（目录划分是否合理）
3. 潜在的架构问题
4. 建议关注的重点文件"""

        system = "你是一个代码结构分析专家。简洁分析，输出要点。"
        return self.call(system, prompt)

    def _detect_language(self, ext: str) -> str:
        mapping = {
            ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript",
            ".jsx": "React JSX", ".tsx": "React TSX", ".java": "Java",
            ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP",
            ".c": "C", ".cpp": "C++", ".h": "C/C++ Header",
            ".cs": "C#", ".swift": "Swift", ".kt": "Kotlin",
            ".vue": "Vue", ".svelte": "Svelte",
            ".html": "HTML", ".css": "CSS", ".scss": "SCSS",
            ".json": "JSON", ".yaml": "YAML", ".yml": "YAML",
            ".toml": "TOML", ".xml": "XML", ".md": "Markdown",
            ".sql": "SQL", ".sh": "Shell", ".bash": "Bash",
            ".dockerfile": "Docker", ".tf": "Terraform",
        }
        return mapping.get(ext, "Other")
