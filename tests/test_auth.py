import pytest
from unittest.mock import Mock, MagicMock


class TestAuthManager:
    def test_init(self):
        """测试初始化"""
        from common.auth import AuthManager

        mock_client = Mock()
        config = {
            'login_url': '/api/login',
            'username': 'test',
            'password': 'pass'
        }

        auth = AuthManager(mock_client, config)

        assert auth.client == mock_client
        assert auth.config == config
        assert auth._token is None

    def test_login_success(self):
        """测试登录成功"""
        from common.auth import AuthManager

        mock_response = Mock()
        mock_response.json.return_value = {'code': 0, 'data': {'token': 'abc123'}}

        mock_client = Mock()
        mock_client.post.return_value = mock_response

        config = {
            'login_url': '/api/login',
            'username': 'test',
            'password': 'pass'
        }

        auth = AuthManager(mock_client, config)
        token = auth.login()

        assert token == 'abc123'
        assert auth._token == 'abc123'
        mock_client.set_token.assert_called_once_with('abc123')

    def test_get_token_auto_login(self):
        """测试获取 token 时自动登录"""
        from common.auth import AuthManager

        mock_response = Mock()
        mock_response.json.return_value = {'code': 0, 'data': {'token': 'xyz789'}}

        mock_client = Mock()
        mock_client.post.return_value = mock_response

        config = {
            'login_url': '/api/login',
            'username': 'test',
            'password': 'pass'
        }

        auth = AuthManager(mock_client, config)
        token = auth.get_token()

        assert token == 'xyz789'
        mock_client.post.assert_called_once()

    def test_get_token_cached(self):
        """测试 token 缓存"""
        from common.auth import AuthManager

        mock_client = Mock()
        config = {
            'login_url': '/api/login',
            'username': 'test',
            'password': 'pass'
        }

        auth = AuthManager(mock_client, config)
        auth._token = 'cached_token'

        token = auth.get_token()

        assert token == 'cached_token'
        mock_client.post.assert_not_called()
