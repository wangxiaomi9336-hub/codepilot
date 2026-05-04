"""Security Agent - 安全审计"""
from agents.base import BaseAgent


class SecurityAgent(BaseAgent):
    name = "security"
    description = "安全审计 Agent"

    def audit(self, files_info: list, code_samples: dict) -> str:
        """安全审计代码"""
        files_text = "\n".join(f"--- {f['path']} ---\n{code_samples.get(f['path'], '')[:3000]}"
                               for f in files_info[:30])

        prompt = f"""对以下代码进行安全审计，检测常见安全漏洞：

{files_text}

请检查以下安全问题：
1. SQL 注入（未使用参数化查询）
2. XSS 跨站脚本
3. 命令注入（os.system, subprocess with shell=True）
4. 硬编码密钥/密码/API Key
5. 路径遍历漏洞
6. 不安全的反序列化（pickle.loads, eval, exec）
7. 不安全的随机数生成
8. CORS 配置问题
9. SSRF 服务端请求伪造
10. 敏感信息泄露（日志中打印密码等）

对每个发现的问题，输出：
- 文件路径和行号
- 漏洞类型和严重程度（高/中/低）
- 具体代码片段
- 修复建议"""

        system = "你是一个资深安全审计专家。严格检查代码安全问题，不要遗漏。"
        return self.call(system, prompt)
