"""
智谱AI Python SDK集成工具
直接使用智谱AI的Python SDK
"""
import json
import asyncio
from typing import List, Dict, Optional
from dataclasses import dataclass
import logging

try:
    from zhipuai import ZhipuAI
except ImportError:
    ZhipuAI = None

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    """LLM响应数据类"""
    success: bool
    content: str
    raw_output: Optional[str] = None
    error: Optional[str] = None


class ZhipuWrapper:
    """智谱AI Python包装器"""

    def __init__(self, api_key: str = None):
        """
        初始化智谱AI包装器

        Args:
            api_key: 智谱AI API密钥
        """
        if ZhipuAI is None:
            raise ImportError("请安装智谱AI Python SDK: pip install zhipuai")

        self.api_key = api_key
        self.client = None

        if api_key:
            self.client = ZhipuAI(api_key=api_key)

    async def chat_completion(
        self,
        prompt: str,
        system_prompt: str = None,
        thinking: bool = False,
        model: str = "glm-4.7",
        max_retries: int = 3
    ) -> LLMResponse:
        """
        调用智谱AI聊天完成API

        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词（可选）
            thinking: 是否启用链式思考
            model: 模型名称
            max_retries: 最大重试次数

        Returns:
            LLMResponse对象
        """
        if not self.client:
            return LLMResponse(
                success=False,
                content="",
                error="智谱AI客户端未初始化"
            )

        # 构建消息列表
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        # 执行请求
        for attempt in range(max_retries):
            try:
                logger.info(f"调用智谱AI API (尝试 {attempt + 1}/{max_retries})")

                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=0.7,
                )

                # 提取响应内容
                content = response.choices[0].message.content
                logger.info(f"智谱AI响应成功，内容长度: {len(content)}")

                return LLMResponse(
                    success=True,
                    content=content,
                    raw_output=json.dumps({
                        "id": response.id,
                        "model": response.model,
                        "choices": [{"message": {"content": content}}]
                    }, ensure_ascii=False)
                )

            except Exception as e:
                error_msg = f"智谱AI API调用失败 (尝试 {attempt + 1}/{max_retries}): {str(e)}"
                logger.error(error_msg)

                if attempt < max_retries - 1:
                    # 指数退避
                    await asyncio.sleep(2 * (attempt + 1))
                else:
                    return LLMResponse(
                        success=False,
                        content="",
                        error=error_msg
                    )

        return LLMResponse(
            success=False,
            content="",
            error=f"失败，已重试 {max_retries} 次"
        )


# 全局客户端实例
_zhipu_client: Optional[ZhipuWrapper] = None


def get_zhipu_client(api_key: str = None) -> ZhipuWrapper:
    """
    获取智谱AI客户端实例

    Args:
        api_key: 智谱AI API密钥（可选）

    Returns:
        ZhipuWrapper实例
    """
    global _zhipu_client

    if _zhipu_client is None:
        # 从配置文件读取API密钥
        if api_key is None:
            import os
            config_path = os.path.join(os.path.dirname(__file__), '../../.z-ai-config')
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    api_key = config.get('apiKey')
            except Exception as e:
                logger.error(f"读取配置文件失败: {str(e)}")

        if api_key:
            _zhipu_client = ZhipuWrapper(api_key=api_key)
        else:
            logger.error("未找到智谱AI API密钥")
            _zhipu_client = ZhipuWrapper()  # 创建未初始化的客户端

    return _zhipu_client
