# 接口自动化测试框架实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 搭建一个基于 pytest + requests + allure 的接口自动化测试框架

**Architecture:** 分层架构，配置层(config) -> 公共层(common) -> 用例层(testcases)，通过 pytest fixtures 串联各层，支持多环境切换和数据驱动测试

**Tech Stack:** Python 3.8+, pytest, requests, allure-pytest, PyYAML, pymysql

---

## Task 1: 项目初始化

**Files:**
- Create: `requirements.txt`
- Create: `pytest.ini`
- Create: `.gitignore`
- Create: `config/`, `common/`, `data/`, `testcases/`, `api/`, `reports/` 目录

**Step 1: 创建目录结构**

```bash
mkdir -p config/env common data/user api testcases reports
touch common/__init__.py api/__init__.py testcases/__init__.py
```

**Step 2: 创建 requirements.txt**

```
requests>=2.28.0
pytest>=7.4.0
pytest-xdist>=3.3.0
allure-pytest>=2.13.0
PyYAML>=6.0
pymysql>=1.1.0
```

**Step 3: 创建 pytest.ini**

```ini
[pytest]
addopts = -v --alluredir=reports/allure-results
testpaths = testcases
markers =
    smoke: 冒烟测试
    regression: 回归测试
    serial: 串行执行
```

**Step 4: 创建 .gitignore**

```
__pycache__/
*.py[cod]
*$py.class
.pytest_cache/
reports/
.env
*.log
.idea/
.vscode/
*.egg-info/
dist/
build/
venv/
.venv/
```

**Step 5: 安装依赖**

Run: `pip install -r requirements.txt`

**Step 6: 验证 pytest 安装**

Run: `pytest --version`
Expected: 显示 pytest 版本号

**Step 7: Commit**

```bash
git add .
git commit -m "feat: initialize project structure and dependencies"
```

---

## Task 2: 工具函数模块

**Files:**
- Create: `common/utils.py`
- Create: `tests/test_utils.py`

**Step 1: 创建 tests 目录**

```bash
mkdir -p tests
touch tests/__init__.py
```

**Step 2: 编写 load_yaml 的测试**

Create `tests/test_utils.py`:

```python
import os
import tempfile
import pytest


class TestLoadYaml:
    def test_load_yaml_basic(self):
        """测试基本 YAML 加载"""
        from common.utils import load_yaml

        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("name: test\nvalue: 123")
            f.flush()

            result = load_yaml(f.name)
            assert result['name'] == 'test'
            assert result['value'] == 123

        os.unlink(f.name)

    def test_load_yaml_with_env_var(self):
        """测试环境变量替换"""
        from common.utils import load_yaml

        os.environ['TEST_VAR'] = 'secret_value'

        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("password: ${TEST_VAR}")
            f.flush()

            result = load_yaml(f.name)
            assert result['password'] == 'secret_value'

        os.unlink(f.name)
        del os.environ['TEST_VAR']


class TestReplaceEnvVars:
    def test_replace_single_var(self):
        """测试单个环境变量替换"""
        from common.utils import replace_env_vars

        os.environ['MY_VAR'] = 'hello'
        result = replace_env_vars("value: ${MY_VAR}")
        assert result == "value: hello"
        del os.environ['MY_VAR']

    def test_replace_multiple_vars(self):
        """测试多个环境变量替换"""
        from common.utils import replace_env_vars

        os.environ['VAR1'] = 'aaa'
        os.environ['VAR2'] = 'bbb'
        result = replace_env_vars("${VAR1}-${VAR2}")
        assert result == "aaa-bbb"
        del os.environ['VAR1']
        del os.environ['VAR2']

    def test_missing_env_var_unchanged(self):
        """测试未定义的环境变量保持原样"""
        from common.utils import replace_env_vars

        result = replace_env_vars("${UNDEFINED_VAR}")
        assert result == "${UNDEFINED_VAR}"
```

**Step 3: 运行测试验证失败**

Run: `pytest tests/test_utils.py -v`
Expected: FAIL，ModuleNotFoundError

**Step 4: 实现 common/utils.py**

```python
"""工具函数模块"""
import os
import re
from pathlib import Path

import yaml


def replace_env_vars(content: str) -> str:
    """替换字符串中的环境变量占位符 ${VAR_NAME}

    Args:
        content: 包含环境变量占位符的字符串

    Returns:
        替换后的字符串，未定义的环境变量保持原样
    """
    pattern = r'\$\{([^}]+)\}'

    def replacer(match):
        var_name = match.group(1)
        return os.environ.get(var_name, match.group(0))

    return re.sub(pattern, replacer, content)


def load_yaml(file_path: str) -> dict:
    """加载 YAML 文件，支持环境变量替换

    Args:
        file_path: YAML 文件路径

    Returns:
        解析后的字典
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    content = replace_env_vars(content)
    return yaml.safe_load(content)


def get_project_root() -> Path:
    """获取项目根目录"""
    return Path(__file__).parent.parent


def get_test_data(module: str, case_name: str = None) -> dict:
    """获取测试数据

    Args:
        module: 模块路径，如 "user/login"
        case_name: 用例名称，如果为 None 则返回整个文件数据

    Returns:
        测试数据字典
    """
    root = get_project_root()
    file_path = root / 'data' / f'{module}.yaml'
    data = load_yaml(str(file_path))

    if case_name:
        return data.get(case_name)
    return data
```

**Step 5: 运行测试验证通过**

Run: `pytest tests/test_utils.py -v`
Expected: 5 passed

**Step 6: Commit**

```bash
git add .
git commit -m "feat: add utils module with yaml loading and env var support"
```

---

## Task 3: 配置管理模块

**Files:**
- Modify: `common/utils.py`
- Create: `config/config.yaml`
- Create: `config/env/dev.yaml`
- Create: `config/env/test.yaml`
- Create: `config/env/prod.yaml`
- Create: `tests/test_config.py`

**Step 1: 编写配置加载测试**

Create `tests/test_config.py`:

```python
import os
import tempfile
import pytest


class TestLoadConfig:
    def test_load_config_default_env(self, tmp_path):
        """测试默认环境配置加载"""
        from common.utils import load_config

        # 创建临时配置目录
        config_dir = tmp_path / "config"
        config_dir.mkdir()
        env_dir = config_dir / "env"
        env_dir.mkdir()

        # 主配置
        (config_dir / "config.yaml").write_text("env: test\ntimeout: 30")
        # 环境配置
        (env_dir / "test.yaml").write_text("base_url: https://api-test.example.com")

        config = load_config(config_path=str(config_dir))

        assert config['env'] == 'test'
        assert config['timeout'] == 30
        assert config['base_url'] == 'https://api-test.example.com'

    def test_load_config_override_env(self, tmp_path):
        """测试命令行参数覆盖环境"""
        from common.utils import load_config

        config_dir = tmp_path / "config"
        config_dir.mkdir()
        env_dir = config_dir / "env"
        env_dir.mkdir()

        (config_dir / "config.yaml").write_text("env: test")
        (env_dir / "test.yaml").write_text("base_url: https://test.com")
        (env_dir / "dev.yaml").write_text("base_url: https://dev.com")

        config = load_config(env='dev', config_path=str(config_dir))

        assert config['env'] == 'dev'
        assert config['base_url'] == 'https://dev.com'
```

**Step 2: 运行测试验证失败**

Run: `pytest tests/test_config.py -v`
Expected: FAIL，AttributeError: module has no attribute 'load_config'

**Step 3: 在 utils.py 中添加 load_config**

在 `common/utils.py` 末尾添加：

```python
def load_config(env: str = None, config_path: str = None) -> dict:
    """加载配置

    优先级：env 参数 > API_ENV 环境变量 > config.yaml 中的 env

    Args:
        env: 环境名称（dev/test/prod）
        config_path: 配置目录路径，默认为项目根目录下的 config

    Returns:
        合并后的配置字典
    """
    if config_path is None:
        config_path = str(get_project_root() / 'config')

    # 加载主配置
    main_config_path = os.path.join(config_path, 'config.yaml')
    config = load_yaml(main_config_path)

    # 确定环境
    if env is None:
        env = os.environ.get('API_ENV', config.get('env', 'test'))
    config['env'] = env

    # 加载环境配置
    env_config_path = os.path.join(config_path, 'env', f'{env}.yaml')
    if os.path.exists(env_config_path):
        env_config = load_yaml(env_config_path)
        config.update(env_config)

    return config
```

**Step 4: 运行测试验证通过**

Run: `pytest tests/test_config.py -v`
Expected: 2 passed

**Step 5: 创建配置文件**

Create `config/config.yaml`:

```yaml
# 当前环境：dev / test / prod
env: test

# 全局配置
timeout: 30
retry: 2
```

Create `config/env/dev.yaml`:

```yaml
base_url: https://api-dev.example.com

db:
  host: 127.0.0.1
  port: 3306
  user: root
  password: ${DB_PASSWORD}
  database: dev_db

auth:
  login_url: /api/v1/login
  username: dev_user
  password: ${TEST_PASSWORD}
```

Create `config/env/test.yaml`:

```yaml
base_url: https://api-test.example.com

db:
  host: 127.0.0.1
  port: 3306
  user: root
  password: ${DB_PASSWORD}
  database: test_db

auth:
  login_url: /api/v1/login
  username: test_user
  password: ${TEST_PASSWORD}
```

Create `config/env/prod.yaml`:

```yaml
base_url: https://api.example.com

# 生产环境通常不配置数据库直连
# db:
#   host: ...

auth:
  login_url: /api/v1/login
  username: ${PROD_USERNAME}
  password: ${PROD_PASSWORD}
```

**Step 6: Commit**

```bash
git add .
git commit -m "feat: add config management with multi-environment support"
```

---

## Task 4: HTTP 客户端

**Files:**
- Create: `common/http_client.py`
- Create: `tests/test_http_client.py`

**Step 1: 编写 HTTP 客户端测试**

Create `tests/test_http_client.py`:

```python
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
```

**Step 2: 运行测试验证失败**

Run: `pytest tests/test_http_client.py -v`
Expected: FAIL，ModuleNotFoundError

**Step 3: 实现 HTTP 客户端**

Create `common/http_client.py`:

```python
"""HTTP 客户端封装"""
import json
import logging

import allure
import requests

logger = logging.getLogger(__name__)


class HttpClient:
    """HTTP 客户端，封装 requests 库"""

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
            request_info = {
                "method": method,
                "url": url,
                "headers": dict(self.session.headers),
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
```

**Step 4: 运行测试验证通过**

Run: `pytest tests/test_http_client.py -v`
Expected: 4 passed

**Step 5: Commit**

```bash
git add .
git commit -m "feat: add HTTP client with allure integration"
```

---

## Task 5: 数据库客户端

**Files:**
- Create: `common/db_client.py`
- Create: `tests/test_db_client.py`

**Step 1: 编写数据库客户端测试**

Create `tests/test_db_client.py`:

```python
import pytest
from unittest.mock import Mock, patch, MagicMock


class TestMySQLClient:
    @patch('pymysql.connect')
    def test_init(self, mock_connect):
        """测试初始化连接"""
        from common.db_client import MySQLClient

        config = {
            'host': '127.0.0.1',
            'port': 3306,
            'user': 'root',
            'password': 'pass',
            'database': 'test_db'
        }

        client = MySQLClient(config)

        mock_connect.assert_called_once_with(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='pass',
            database='test_db',
            charset='utf8mb4',
            cursorclass=pytest.importorskip('pymysql.cursors').DictCursor
        )

    @patch('pymysql.connect')
    def test_query(self, mock_connect):
        """测试查询"""
        from common.db_client import MySQLClient

        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [{'id': 1, 'name': 'test'}]
        mock_cursor.__enter__ = Mock(return_value=mock_cursor)
        mock_cursor.__exit__ = Mock(return_value=False)

        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        client = MySQLClient({'host': 'localhost', 'port': 3306, 'user': 'root', 'password': '', 'database': 'test'})
        result = client.query("SELECT * FROM users WHERE id = %s", (1,))

        assert result == [{'id': 1, 'name': 'test'}]
        mock_cursor.execute.assert_called_once_with("SELECT * FROM users WHERE id = %s", (1,))

    @patch('pymysql.connect')
    def test_query_one(self, mock_connect):
        """测试查询单条"""
        from common.db_client import MySQLClient

        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = {'id': 1, 'name': 'test'}
        mock_cursor.__enter__ = Mock(return_value=mock_cursor)
        mock_cursor.__exit__ = Mock(return_value=False)

        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        client = MySQLClient({'host': 'localhost', 'port': 3306, 'user': 'root', 'password': '', 'database': 'test'})
        result = client.query_one("SELECT * FROM users WHERE id = %s", (1,))

        assert result == {'id': 1, 'name': 'test'}

    @patch('pymysql.connect')
    def test_execute(self, mock_connect):
        """测试执行 SQL"""
        from common.db_client import MySQLClient

        mock_cursor = MagicMock()
        mock_cursor.execute.return_value = 1
        mock_cursor.__enter__ = Mock(return_value=mock_cursor)
        mock_cursor.__exit__ = Mock(return_value=False)

        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        client = MySQLClient({'host': 'localhost', 'port': 3306, 'user': 'root', 'password': '', 'database': 'test'})
        result = client.execute("UPDATE users SET name = %s WHERE id = %s", ('new', 1))

        assert result == 1
        mock_conn.commit.assert_called_once()
```

**Step 2: 运行测试验证失败**

Run: `pytest tests/test_db_client.py -v`
Expected: FAIL，ModuleNotFoundError

**Step 3: 实现数据库客户端**

Create `common/db_client.py`:

```python
"""数据库客户端封装"""
import logging
from typing import List, Dict, Any, Optional

import pymysql
from pymysql.cursors import DictCursor

logger = logging.getLogger(__name__)


class MySQLClient:
    """MySQL 数据库客户端"""

    def __init__(self, config: dict):
        """初始化数据库连接

        Args:
            config: 数据库配置字典，包含 host, port, user, password, database
        """
        self.conn = pymysql.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            charset='utf8mb4',
            cursorclass=DictCursor
        )
        logger.info(f"Connected to MySQL: {config['host']}:{config['port']}/{config['database']}")

    def query(self, sql: str, params: tuple = None) -> List[Dict[str, Any]]:
        """执行查询，返回所有结果

        Args:
            sql: SQL 语句
            params: 参数元组

        Returns:
            字典列表
        """
        with self.conn.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()

    def query_one(self, sql: str, params: tuple = None) -> Optional[Dict[str, Any]]:
        """执行查询，返回单条结果

        Args:
            sql: SQL 语句
            params: 参数元组

        Returns:
            字典或 None
        """
        with self.conn.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()

    def execute(self, sql: str, params: tuple = None) -> int:
        """执行增删改语句

        Args:
            sql: SQL 语句
            params: 参数元组

        Returns:
            影响的行数
        """
        with self.conn.cursor() as cursor:
            result = cursor.execute(sql, params)
            self.conn.commit()
            return result

    def close(self):
        """关闭连接"""
        if self.conn:
            self.conn.close()
            logger.info("MySQL connection closed")
```

**Step 4: 运行测试验证通过**

Run: `pytest tests/test_db_client.py -v`
Expected: 4 passed

**Step 5: Commit**

```bash
git add .
git commit -m "feat: add MySQL client for database validation"
```

---

## Task 6: 认证模块

**Files:**
- Create: `common/auth.py`
- Create: `tests/test_auth.py`

**Step 1: 编写认证模块测试**

Create `tests/test_auth.py`:

```python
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
```

**Step 2: 运行测试验证失败**

Run: `pytest tests/test_auth.py -v`
Expected: FAIL，ModuleNotFoundError

**Step 3: 实现认证模块**

Create `common/auth.py`:

```python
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
```

**Step 4: 运行测试验证通过**

Run: `pytest tests/test_auth.py -v`
Expected: 4 passed

**Step 5: Commit**

```bash
git add .
git commit -m "feat: add auth manager for token-based authentication"
```

---

## Task 7: Pytest Fixtures

**Files:**
- Create: `conftest.py`

**Step 1: 创建 conftest.py**

```python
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
```

**Step 2: 验证语法**

Run: `python -c "import conftest; print('OK')"`
Expected: OK

**Step 3: Commit**

```bash
git add conftest.py
git commit -m "feat: add pytest fixtures for config, http, auth, and db"
```

---

## Task 8: 示例测试数据和用例

**Files:**
- Create: `data/user/login.yaml`
- Create: `testcases/test_user.py`

**Step 1: 创建测试数据**

Create `data/user/login.yaml`:

```yaml
# 登录接口测试数据

test_login_success:
  description: "正常登录"
  request:
    username: "testuser"
    password: "123456"
  expected:
    status_code: 200
    json:
      code: 0
      message: "success"

test_login_wrong_password:
  description: "密码错误"
  request:
    username: "testuser"
    password: "wrong_password"
  expected:
    status_code: 200
    json:
      code: 1001
      message: "密码错误"

test_login_empty_username:
  description: "用户名为空"
  request:
    username: ""
    password: "123456"
  expected:
    status_code: 200
    json:
      code: 1002
      message: "用户名不能为空"

# 参数化测试数据
test_login_params:
  - username: "user1"
    password: "pass1"
    expect_code: 0
    description: "用户1登录"
  - username: "user2"
    password: "pass2"
    expect_code: 0
    description: "用户2登录"
  - username: ""
    password: "pass"
    expect_code: 1002
    description: "空用户名"
```

**Step 2: 创建示例测试用例**

Create `testcases/test_user.py`:

```python
"""用户模块测试用例"""
import allure
import pytest

from common.utils import get_test_data


@allure.feature("用户模块")
@allure.story("登录")
class TestLogin:
    """登录功能测试"""

    @allure.title("正常登录")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_login_success(self, http_client):
        """测试正常登录场景"""
        data = get_test_data("user/login", "test_login_success")

        with allure.step("发送登录请求"):
            resp = http_client.post("/api/v1/login", json=data['request'])

        with allure.step("验证响应状态码"):
            assert resp.status_code == data['expected']['status_code']

        with allure.step("验证响应内容"):
            result = resp.json()
            assert result['code'] == data['expected']['json']['code']

    @allure.title("密码错误")
    @pytest.mark.regression
    def test_login_wrong_password(self, http_client):
        """测试密码错误场景"""
        data = get_test_data("user/login", "test_login_wrong_password")

        resp = http_client.post("/api/v1/login", json=data['request'])

        assert resp.status_code == data['expected']['status_code']
        result = resp.json()
        assert result['code'] == data['expected']['json']['code']
        assert result['message'] == data['expected']['json']['message']

    @allure.title("登录参数化测试-{case[description]}")
    @pytest.mark.regression
    @pytest.mark.parametrize("case", get_test_data("user/login", "test_login_params") or [])
    def test_login_parametrize(self, http_client, case):
        """参数化登录测试"""
        resp = http_client.post("/api/v1/login", json={
            "username": case['username'],
            "password": case['password']
        })

        result = resp.json()
        assert result['code'] == case['expect_code'], f"期望 code={case['expect_code']}, 实际={result['code']}"
```

**Step 3: 验证用例收集（不实际运行）**

Run: `pytest testcases/test_user.py --collect-only`
Expected: 显示收集到的测试用例

**Step 4: Commit**

```bash
git add .
git commit -m "feat: add sample test data and test cases"
```

---

## Task 9: Jenkins 集成

**Files:**
- Create: `Jenkinsfile`

**Step 1: 创建 Jenkinsfile**

```groovy
pipeline {
    agent any

    parameters {
        choice(name: 'ENV', choices: ['test', 'dev', 'prod'], description: '运行环境')
        choice(name: 'MARKER', choices: ['smoke', 'regression', 'all'], description: '用例标签')
        string(name: 'PARALLEL', defaultValue: '0', description: '并发数，0表示不并发')
    }

    environment {
        PYTHONPATH = "${WORKSPACE}"
    }

    stages {
        stage('检出代码') {
            steps {
                checkout scm
            }
        }

        stage('安装依赖') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -r requirements.txt
                '''
            }
        }

        stage('运行测试') {
            steps {
                script {
                    def marker = params.MARKER == 'all' ? '' : "-m ${params.MARKER}"
                    def parallel = params.PARALLEL == '0' ? '' : "-n ${params.PARALLEL}"

                    sh """
                        . venv/bin/activate
                        pytest --env=${params.ENV} ${marker} ${parallel} --alluredir=reports/allure-results || true
                    """
                }
            }
        }
    }

    post {
        always {
            allure includeProperties: false,
                   results: [[path: 'reports/allure-results']]

            cleanWs()
        }
        failure {
            echo '测试执行失败，请检查日志'
        }
        success {
            echo '测试执行成功'
        }
    }
}
```

**Step 2: Commit**

```bash
git add Jenkinsfile
git commit -m "feat: add Jenkins pipeline configuration"
```

---

## Task 10: 项目状态文档

**Files:**
- Create: `docs/project-status.md`

**Step 1: 创建项目状态文档**

Create `docs/project-status.md`:

```markdown
# 项目状态

## 已完成
- [x] 框架设计
- [x] 项目初始化和依赖
- [x] 工具函数模块 (common/utils.py)
- [x] 配置管理模块
- [x] HTTP 客户端 (common/http_client.py)
- [x] 数据库客户端 (common/db_client.py)
- [x] 认证模块 (common/auth.py)
- [x] Pytest Fixtures (conftest.py)
- [x] 示例测试数据和用例
- [x] Jenkins 集成

## 进行中
- [ ] 无

## 待开始
- [ ] 根据实际 API 编写更多测试用例
- [ ] 配置真实环境信息

## 问题/阻碍
- 无

## 下次继续
从这里开始：根据实际项目 API 文档，在 data/ 目录创建测试数据，在 testcases/ 目录编写测试用例
```

**Step 2: Commit**

```bash
git add docs/project-status.md
git commit -m "docs: add project status tracking"
```

---

## Task 11: 运行全部测试

**Step 1: 运行单元测试**

Run: `pytest tests/ -v`
Expected: 所有测试通过

**Step 2: 查看测试覆盖的模块**

Run: `pytest tests/ -v --tb=short`
Expected: 显示所有通过的测试

---

## 运行命令参考

```bash
# 运行全部测试
pytest

# 运行冒烟测试
pytest -m smoke

# 指定环境运行
pytest --env=dev

# 并发运行
pytest -n 4

# 生成并查看 Allure 报告
pytest --alluredir=reports/allure-results
allure serve reports/allure-results
```
