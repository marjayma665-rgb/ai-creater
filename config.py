"""
配置管理模块：加载环境变量，统一管理 API Key 与模型参数。
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """全局配置类"""

    # DeepSeek API
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

    # 生成参数
    MAX_TOKENS = 4096
    TEMPERATURE = 0.8
    TOP_P = 0.9

    # 应用配置
    APP_TITLE = "AI 创意企划师"
    APP_SUBTITLE = "自媒体可视化创意企划 & 高颜值创作日志平台"

    # 免费用户每日生成限制
    FREE_DAILY_LIMIT = 5

    @classmethod
    def validate(cls):
        """验证必要配置是否完整"""
        if not cls.DEEPSEEK_API_KEY or cls.DEEPSEEK_API_KEY == "sk-xxxxxxxxxxxxxxxx":
            raise ValueError("请在 .env 文件中设置有效的 DEEPSEEK_API_KEY")
        return True
