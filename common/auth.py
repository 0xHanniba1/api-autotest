"""认证管理模块"""
import logging
from typing import Optional

from common.http_client import HttpClient

logger = logging.getLogger(__name__)


class AuthManager:
    """认证管理器，处理登录和 token 管理"""

    def __init__(self, http_client: HttpClient, config: dict):
        """初始化

        Args:
            http_client: HTTP 客户端实例
            config: 认证配置，包含 login_url, username, password
        """
        self.client = http_client
        self.config = config
        self._token: Optional[str] = None

    def login(self) -> str:
        """执行登录，获取并缓存 token

        Returns:
            认证 token
        """
        login_url = self.config['login_url']
        username = self.config['username']
        password = self.config['password']

        logger.info(f"Logging in as {username}")

        response = self.client.post(login_url, json={
            'username': username,
            'password': password
        })

        result = response.json()

        # 支持多种响应格式
        if 'data' in result and 'token' in result['data']:
            token = result['data']['token']
        elif 'token' in result:
            token = result['token']
        else:
            raise ValueError(f"Unexpected login response: {result}")

        self._token = token
        self.client.set_token(token)

        logger.info("Login successful")
        return token

    def get_token(self) -> str:
        """获取 token，如果未登录则自动登录

        Returns:
            认证 token
        """
        if not self._token:
            self.login()
        return self._token

    def clear_token(self):
        """清除 token 缓存"""
        self._token = None
        logger.info("Token cleared")
