"""Agent 基类 - 封装 API 调用，支持 DeepSeek 和 Anthropic"""
import config
from utils.token_tracker import tracker


class BaseAgent:
    """所有 Agent 的基类"""

    name = "base"
    description = "基础 Agent"

    def __init__(self):
        if config.API_PROVIDER == "deepseek":
            from openai import OpenAI
            self.client = OpenAI(
                api_key=config.DEEPSEEK_API_KEY,
                base_url=config.DEEPSEEK_BASE_URL,
            )
            self.model = config.DEEPSEEK_MODEL
        else:
            import anthropic
            self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
            self.model = config.ANTHROPIC_MODEL

    def call(self, system_prompt: str, user_prompt: str) -> str:
        """调用 API 并追踪 token 消耗"""
        if config.API_PROVIDER == "deepseek":
            return self._call_openai(system_prompt, user_prompt)
        else:
            return self._call_anthropic(system_prompt, user_prompt)

    def _call_openai(self, system_prompt: str, user_prompt: str) -> str:
        """调用 OpenAI 兼容接口（DeepSeek）"""
        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=config.MAX_TOKENS,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        usage = response.usage
        input_tokens = usage.prompt_tokens
        output_tokens = usage.completion_tokens

        tracker.record(
            agent_name=self.name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )

        return response.choices[0].message.content

    def _call_anthropic(self, system_prompt: str, user_prompt: str) -> str:
        """调用 Anthropic 接口"""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=config.MAX_TOKENS,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )

        input_tokens = response.usage.input_tokens
        output_tokens = response.usage.output_tokens
        cache_read = getattr(response.usage, "cache_read_input_tokens", 0) or 0
        cache_create = getattr(response.usage, "cache_creation_input_tokens", 0) or 0

        tracker.record(
            agent_name=self.name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cache_read=cache_read,
            cache_create=cache_create,
        )

        return response.content[0].text
