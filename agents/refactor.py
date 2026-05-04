"""Refactor Agent - 重构建议"""
from agents.base import BaseAgent


class RefactorAgent(BaseAgent):
    name = "refactor"
    description = "重构建议 Agent"

    def generate(self, security_report: str, quality_report: str,
                 deps_report: str, code_samples: dict) -> str:
        """基于审计结果生成重构建议"""
        files_text = "\n".join(f"--- {path} ---\n{code[:2000]}"
                               for path, code in list(code_samples.items())[:10])

        prompt = f"""基于以下审计报告，生成具体的重构方案：

## 安全审计报告
{security_report[:2000]}

## 代码质量报告
{quality_report[:2000]}

## 依赖分析报告
{deps_report[:1000]}

## 相关代码
{files_text}

请生成：
1. 按优先级排序的修复列表（P0/P1/P2）
2. 每个修复的具体代码变更（diff 格式）
3. 重构后的代码示例
4. 修改风险评估"""

        system = "你是一个重构专家。生成可直接应用的代码修复方案。"
        return self.call(system, prompt)
