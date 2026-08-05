"""
DeepSeek API 调用封装模块。
使用 OpenAI SDK 兼容接口，统一管理大模型调用。
"""

from openai import OpenAI
from config import Config


class LLMService:
    """DeepSeek 大模型服务封装"""

    def __init__(self):
        self.client = OpenAI(
            api_key=Config.DEEPSEEK_API_KEY,
            base_url=Config.DEEPSEEK_BASE_URL,
        )
        self.model = Config.DEEPSEEK_MODEL

    def chat(self, system_prompt: str, user_prompt: str, temperature: float = None) -> str:
        """通用对话接口"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature or Config.TEMPERATURE,
                max_tokens=Config.MAX_TOKENS,
                top_p=Config.TOP_P,
                stream=False,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"❌ 生成失败：{str(e)}"

    def generate_plan(self, field: str, platform: str, style: str,
                      strength: str, audience: str) -> str:
        """生成账号创意企划书"""
        from prompt_templates import PLAN_SYSTEM_PROMPT, PLAN_USER_PROMPT
        user_prompt = PLAN_USER_PROMPT.format(
            field=field, platform=platform, style=style,
            strength=strength, audience=audience,
        )
        return self.chat(PLAN_SYSTEM_PROMPT, user_prompt, temperature=0.9)

    def generate_content(self, topic: str, platform: str,
                         content_type: str, style: str, message: str) -> str:
        """生成单篇创意内容"""
        from prompt_templates import CONTENT_SYSTEM_PROMPT, CONTENT_USER_PROMPT
        user_prompt = CONTENT_USER_PROMPT.format(
            topic=topic, platform=platform, content_type=content_type,
            style=style, message=message,
        )
        return self.chat(CONTENT_SYSTEM_PROMPT, user_prompt, temperature=0.85)

    def generate_visual_plan(self, topic: str, style: str,
                             platform: str, image_count: int = 3) -> str:
        """生成视觉配图创意方案"""
        from prompt_templates import VISUAL_SYSTEM_PROMPT, VISUAL_USER_PROMPT
        user_prompt = VISUAL_USER_PROMPT.format(
            topic=topic, style=style, platform=platform, image_count=image_count,
        )
        return self.chat(VISUAL_SYSTEM_PROMPT, user_prompt, temperature=0.9)

    def compose_diary(self, mood: str, created: str, problems: str,
                      feedback: str, inspiration: str) -> str:
        """将碎片化创作记录润色为优美日记"""
        from prompt_templates import DIARY_SYSTEM_PROMPT, DIARY_USER_PROMPT
        user_prompt = DIARY_USER_PROMPT.format(
            mood=mood, created=created, problems=problems,
            feedback=feedback, inspiration=inspiration,
        )
        return self.chat(DIARY_SYSTEM_PROMPT, user_prompt, temperature=0.9)


# 全局单例
llm_service = LLMService()
