"""Test Agent - 自动生成测试"""
from agents.base import BaseAgent


class TestGenAgent(BaseAgent):
    name = "test_gen"
    description = "测试生成 Agent"

    def generate(self, files_info: list, code_samples: dict,
                 quality_report: str) -> str:
        """基于审计结果自动生成测试用例"""
        files_text = "\n".join(f"--- {f['path']} ---\n{code_samples.get(f['path'], '')[:3000]}"
                               for f in files_info[:10])

        prompt = f"""基于以下代码和质量分析，生成单元测试：

## 代码
{files_text}

## 质量分析（关注低分项）
{quality_report[:1500]}

请生成：
1. 针对每个关键函数的单元测试
2. 边界条件测试
3. 异常处理测试
4. 测试文件结构（遵循项目测试框架）

使用 pytest 风格（Python）或 Jest 风格（JavaScript）。"""

        system = "你是一个测试工程师。生成高质量、可运行的测试用例。"
        return self.call(system, prompt)
