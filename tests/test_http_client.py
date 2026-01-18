import json
import pytest
from unittest.mock import Mock, patch


class TestHttpClient:
    def test_init(self):
        """测试初始化"""
        from common.http_client import HttpClient

        client = HttpClient("https://api.example.com", timeout=60)
        assert client.base_url == "https://api.example.com"
        assert client.timeout == 60

    def test_set_token(self):
        """测试设置 token"""
        from common.http_client import HttpClient

        client = HttpClient("https://api.example.com")
        client.set_token("my_token_123")

        assert client.session.headers['Authorization'] == 'Bearer my_token_123'

    @patch('requests.Session.request')
    def test_request_get(self, mock_request):
        """测试 GET 请求"""
        from common.http_client import HttpClient

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = '{"code": 0}'
        mock_request.return_value = mock_response

        client = HttpClient("https://api.example.com")
        resp = client.get("/users")

        mock_request.assert_called_once()
        call_args = mock_request.call_args
        assert call_args[0][0] == 'GET'
        assert call_args[0][1] == 'https://api.example.com/users'

    @patch('requests.Session.request')
    def test_request_post_with_json(self, mock_request):
        """测试 POST 请求带 JSON"""
        from common.http_client import HttpClient

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = '{"code": 0}'
        mock_request.return_value = mock_response

        client = HttpClient("https://api.example.com")
        resp = client.post("/login", json={"username": "test"})

        call_args = mock_request.call_args
        assert call_args[0][0] == 'POST'
        assert call_args[1]['json'] == {"username": "test"}
