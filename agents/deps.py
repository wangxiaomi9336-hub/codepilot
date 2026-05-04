"""Deps Agent - 依赖分析"""
import os
from agents.base import BaseAgent


class DepsAgent(BaseAgent):
    name = "deps"
    description = "依赖分析 Agent"

    def scan_dependencies(self, target_path: str) -> dict:
        """扫描项目依赖文件"""
        deps = {}
        dep_files = {
            "requirements.txt": "pip",
            "package.json": "npm",
            "Pipfile": "pipenv",
            "pyproject.toml": "poetry",
            "go.mod": "go",
            "Cargo.toml": "cargo",
            "pom.xml": "maven",
            "build.gradle": "gradle",
            "Gemfile": "bundler",
            "composer.json": "composer",
        }

        for fname, ecosystem in dep_files.items():
            fpath = os.path.join(target_path, fname)
            if os.path.exists(fpath):
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    deps[fname] = {"ecosystem": ecosystem, "content": content[:5000]}
                except OSError:
                    continue

        return deps

    def analyze(self, deps: dict) -> str:
        """分析依赖安全性"""
        deps_text = "\n\n".join(
            f"--- {fname} ({info['ecosystem']}) ---\n{info['content']}"
            for fname, info in deps.items()
        )

        if not deps_text:
            return "未发现依赖文件。"

        prompt = f"""分析以下项目的依赖：

{deps_text}

请检查：
1. 是否有已知存在安全漏洞的包（列出包名和版本）
2. 是否有不推荐使用的包（已废弃或有更好的替代）
3. 依赖版本是否过于宽松（如 >= 无上限）
4. 是否有不必要的依赖
5. 依赖更新建议"""

        system = "你是一个依赖安全分析专家。检查已知漏洞和最佳实践。"
        return self.call(system, prompt)
