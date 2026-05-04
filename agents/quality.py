"""Quality Agent - 代码质量分析"""
from agents.base import BaseAgent


class QualityAgent(BaseAgent):
    name = "quality"
    description = "代码质量分析 Agent"

    def analyze(self, files_info: list, code_samples: dict) -> str:
        """分析代码质量"""
        files_text = "\n".join(f"--- {f['path']} ---\n{code_samples.get(f['path'], '')[:3000]}"
                               for f in files_info[:30])

        prompt = f"""对以下代码进行质量分析：

{files_text}

请分析以下方面：
1. 代码复杂度（函数过长、嵌套过深）
2. 重复代码
3. 命名规范（变量/函数/类命名是否清晰）
4. 设计模式使用（是否有反模式）
5. 错误处理（异常是否被正确处理）
6. 类型注解（Python/TypeScript 项目）
7. 文档字符串完整性
8. 代码可维护性评分（1-10）

对每个发现的问题，输出：
- 文件路径和行号
- 问题类型
- 具体代码片段
- 改进建议"""

        system = "你是一个代码质量分析专家。客观评估，给出建设性建议。"
        return self.call(system, prompt)
