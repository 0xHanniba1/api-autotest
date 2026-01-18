"""HTTP 客户端封装"""
import json
import logging

import allure
import requests

logger = logging.getLogger(__name__)


class HttpClient:
    """HTTP 客户端，封装 requests 库"""

    SENSITIVE_HEADERS = {'Authorization', 'X-API-Key', 'Cookie', 'X-Auth-Token'}

    def __init__(self, base_url: str, timeout: int = 30):
        """初始化

        Args:
            base_url: API 基础地址
            timeout: 请求超时时间（秒）
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()

    def set_token(self, token: str):
        """设置 Bearer Token

        Args:
            token: 认证 token
        """
        self.session.headers['Authorization'] = f'Bearer {token}'

    def set_header(self, key: str, value: str):
        """设置请求头

        Args:
            key: 头部名称
            value: 头部值
        """
        self.session.headers[key] = value

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        """发送请求

        Args:
            method: HTTP 方法（GET/POST/PUT/DELETE）
            path: 请求路径
            **kwargs: 传递给 requests 的其他参数

        Returns:
            Response 对象
        """
        url = f"{self.base_url}{path}"

        # 设置默认超时
        kwargs.setdefault('timeout', self.timeout)

        # 记录请求信息
        logger.info(f"{method} {url}")

        # 发送请求
        response = self.session.request(method, url, **kwargs)

        # 记录到 Allure 报告
        self._attach_to_allure(method, url, kwargs, response)

        return response

    def _attach_to_allure(self, method: str, url: str, kwargs: dict, response: requests.Response):
        """将请求和响应附加到 Allure 报告"""
        try:
            # Mask sensitive headers
            headers_copy = dict(self.session.headers)
            for key in self.SENSITIVE_HEADERS:
                if key in headers_copy:
                    headers_copy[key] = '***MASKED***'

            request_info = {
                "method": method,
                "url": url,
                "headers": headers_copy,
                "body": kwargs.get('json') or kwargs.get('data')
            }
            allure.attach(
                json.dumps(request_info, indent=2, ensure_ascii=False),
                name="请求详情",
                attachment_type=allure.attachment_type.JSON
            )

            allure.attach(
                response.text,
                name="响应内容",
                attachment_type=allure.attachment_type.JSON
            )
        except Exception as e:
            logger.warning(f"Failed to attach to allure: {e}")

    def get(self, path: str, **kwargs) -> requests.Response:
        """GET 请求"""
        return self.request('GET', path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        """POST 请求"""
        return self.request('POST', path, **kwargs)

    def put(self, path: str, **kwargs) -> requests.Response:
        """PUT 请求"""
        return self.request('PUT', path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        """DELETE 请求"""
        return self.request('DELETE', path, **kwargs)

    def patch(self, path: str, **kwargs) -> requests.Response:
        """PATCH 请求"""
        return self.request('PATCH', path, **kwargs)

    def close(self):
        """关闭会话"""
        self.session.close()
