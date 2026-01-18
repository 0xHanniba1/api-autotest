"""Pytest 配置和 fixtures"""
import logging
import pytest

from common.utils import load_config
from common.http_client import HttpClient
from common.db_client import MySQLClient
from common.auth import AuthManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def pytest_addoption(parser):
    """添加命令行参数"""
    parser.addoption(
        "--env",
        action="store",
        default=None,
        help="运行环境: dev/test/prod"
    )


@pytest.fixture(scope="session")
def config(request):
    """加载配置

    支持通过 --env 参数切换环境
    """
    env = request.config.getoption("--env")
    return load_config(env=env)


@pytest.fixture(scope="session")
def http_client(config):
    """HTTP 客户端，会话级别复用"""
    client = HttpClient(
        base_url=config['base_url'],
        timeout=config.get('timeout', 30)
    )
    yield client
    client.close()


@pytest.fixture(scope="session")
def auth(http_client, config):
    """认证管理器

    自动登录并设置 token
    """
    if 'auth' not in config:
        pytest.skip("未配置认证信息")

    auth_manager = AuthManager(http_client, config['auth'])
    auth_manager.login()
    return auth_manager


@pytest.fixture(scope="function")
def db(config):
    """数据库连接，用例级别

    每个用例使用独立连接，用例结束后自动关闭
    """
    if 'db' not in config:
        pytest.skip("未配置数据库")

    client = MySQLClient(config['db'])
    yield client
    client.close()


# 配置 pytest 标记
def pytest_configure(config):
    """注册自定义标记"""
    config.addinivalue_line("markers", "smoke: 冒烟测试")
    config.addinivalue_line("markers", "regression: 回归测试")
    config.addinivalue_line("markers", "serial: 串行执行")
