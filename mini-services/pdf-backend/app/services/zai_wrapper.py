"""
z-ai-web-dev-sdk Python集成工具
通过子进程调用z-ai CLI工具
"""
import subprocess
import json
import asyncio
from typing import List, Dict, Optional
from dataclasses import dataclass
import logging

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


class ZAIWrapper:
    """z-ai-web-dev-sdk Python包装器"""

    def __init__(self):
        """初始化ZAI包装器"""
        self.binary = "z-ai"  # z-ai CLI命令

    async def chat_completion(
        self,
        prompt: str,
        system_prompt: str = None,
        thinking: bool = False,
        max_retries: int = 3
    ) -> LLMResponse:
        """
        调用z-ai chat命令

        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词（可选）
            thinking: 是否启用链式思考
            max_retries: 最大重试次数

        Returns:
            LLMResponse对象
        """
        # 构建命令
        cmd = [self.binary, "chat", "--prompt", prompt]

        # 添加可选参数
        if system_prompt:
            cmd.extend(["--system", system_prompt])
        if thinking:
            cmd.append("--thinking")

        # 执行命令
        for attempt in range(max_retries):
            try:
                # 记录执行的命令（截断过长的 prompt）
                cmd_log = cmd.copy()
                if len(cmd_log) > 4:
                    cmd_log[3] = cmd_log[3][:100] + "..."
                logger.info(f"Executing z-ai command: {' '.join(cmd_log)}")

                result = await self._run_command(cmd)

                if result.returncode == 0:
                    # 记录原始输出
                    logger.info(f"z-ai CLI stdout: {result.stdout[:500]}...")
                    if result.stderr:
                        logger.info(f"z-ai CLI stderr: {result.stderr[:500]}...")

                    # 尝试解析JSON输出
                    try:
                        data = json.loads(result.stdout)
                        # z-ai CLI 返回的格式是 OpenAI 兼容格式
                        if "choices" in data and len(data["choices"]) > 0:
                            content = data["choices"][0]["message"]["content"]
                        elif "response" in data:
                            content = data["response"]
                        elif "error" in data:
                            # 处理错误响应
                            error_msg = data.get("error", {})
                            if isinstance(error_msg, dict):
                                error_msg = json.dumps(error_msg, ensure_ascii=False)
                            logger.error(f"API returned error: {error_msg}")
                            return LLMResponse(
                                success=False,
                                content="",
                                error=f"API error: {error_msg}",
                                raw_output=result.stdout
                            )
                        else:
                            content = result.stdout
                    except json.JSONDecodeError:
                        content = result.stdout.strip()

                    return LLMResponse(
                        success=True,
                        content=content,
                        raw_output=result.stdout
                    )
                else:
                    logger.error(f"z-ai command failed with return code {result.returncode}")
                    logger.error(f"stderr: {result.stderr}")
                    logger.error(f"stdout: {result.stdout}")

            except Exception as e:
                logger.error(f"Attempt {attempt + 1} failed: {str(e)}")

            if attempt < max_retries - 1:
                # 指数退避
                await asyncio.sleep(1 * (attempt + 1))

        return LLMResponse(
            success=False,
            content="",
            error=f"Failed after {max_retries} attempts"
        )

    async def _run_command(self, cmd: List[str]) -> subprocess.CompletedProcess:
        """
        运行命令（异步版本）

        Args:
            cmd: 命令列表

        Returns:
            CompletedProcess对象
        """
        try:
            # 使用asyncio运行subprocess
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=120  # 2分钟超时
                )
            )
            return result
        except subprocess.TimeoutExpired:
            logger.error("Command timeout")
            raise
        except Exception as e:
            logger.error(f"Command execution failed: {str(e)}")
            raise

    def chat_completion_sync(
        self,
        prompt: str,
        system_prompt: str = None,
        thinking: bool = False
    ) -> LLMResponse:
        """
        同步版本的chat_completion（用于兼容性）

        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词（可选）
            thinking: 是否启用链式思考

        Returns:
            LLMResponse对象
        """
        # 构建命令
        cmd = [self.binary, "chat", "--prompt", prompt]

        # 添加可选参数
        if system_prompt:
            cmd.extend(["--system", system_prompt])
        if thinking:
            cmd.append("--thinking")

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.returncode == 0:
                # 尝试解析JSON输出
                try:
                    data = json.loads(result.stdout)
                    content = data.get("response", result.stdout)
                except json.JSONDecodeError:
                    content = result.stdout.strip()

                return LLMResponse(
                    success=True,
                    content=content,
                    raw_output=result.stdout
                )
            else:
                return LLMResponse(
                    success=False,
                    content="",
                    error=result.stderr
                )

        except subprocess.TimeoutExpired:
            return LLMResponse(
                success=False,
                content="",
                error="Command timeout"
            )
        except Exception as e:
            return LLMResponse(
                success=False,
                content="",
                error=str(e)
            )


# 单例模式
_zai_instance = None


def get_zai_client() -> ZAIWrapper:
    """获取ZAI客户端单例"""
    global _zai_instance
    if _zai_instance is None:
        _zai_instance = ZAIWrapper()
    return _zai_instance
