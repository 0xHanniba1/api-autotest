# 接口自动化测试框架设计

## 概述

基于 pytest + requests + allure 的接口自动化测试框架。

## 需求规格

| 需求项 | 选择 |
|--------|------|
| API 类型 | RESTful |
| 环境 | 多环境切换（dev/test/prod） |
| 认证 | Token/Bearer |
| 测试数据 | YAML 文件 |
| 数据库校验 | 可选支持 MySQL |
| Mock | 暂不需要 |
| CI/CD | Jenkins |
| 并发执行 | 可选支持 |

## 项目结构

```
api-autotest/
├── config/                    # 配置文件
│   ├── config.yaml           # 主配置（环境切换）
│   └── env/
│       ├── dev.yaml          # 开发环境配置
│       ├── test.yaml         # 测试环境配置
│       └── prod.yaml         # 生产环境配置
├── data/                      # 测试数据（YAML）
│   └── user/
│       └── login.yaml
├── api/                       # 接口封装层
│   └── user_api.py
├── common/                    # 公共模块
│   ├── http_client.py        # 请求封装
│   ├── db_client.py          # 数据库操作
│   ├── auth.py               # 认证处理
│   └── utils.py              # 工具函数
├── testcases/                 # 测试用例
│   └── test_user.py
├── conftest.py               # pytest fixtures
├── pytest.ini                # pytest 配置
├── requirements.txt          # 依赖
└── Jenkinsfile               # Jenkins 流水线
```

## 配置管理

### 主配置 config/config.yaml

```yaml
# 当前环境：dev / test / prod
env: test

# 全局配置
timeout: 30
retry: 2
```

### 环境配置 config/env/test.yaml

```yaml
base_url: https://api-test.example.com
db:
  host: 127.0.0.1
  port: 3306
  user: root
  password: ${DB_PASSWORD}  # 支持环境变量
  database: test_db

auth:
  login_url: /api/v1/login
  username: testuser
  password: ${TEST_PASSWORD}
```

### 环境切换方式

1. 修改 `config.yaml` 中的 `env` 值
2. 命令行参数：`pytest --env=prod`
3. 环境变量：`export API_ENV=prod`

优先级：命令行参数 > 环境变量 > 配置文件

## HTTP 客户端

### common/http_client.py

```python
class HttpClient:
    def __init__(self, base_url, timeout=30):
        self.session = requests.Session()
        self.base_url = base_url
        self.timeout = timeout

    def set_token(self, token):
        """设置认证 token"""
        self.session.headers['Authorization'] = f'Bearer {token}'

    def request(self, method, path, **kwargs):
        """统一请求入口，自动处理：
        - URL 拼接
        - 超时设置
        - 日志记录
        - Allure 附件（请求/响应详情）
        """
        url = self.base_url + path
        response = self.session.request(method, url, timeout=self.timeout, **kwargs)
        # 记录到 allure
        return response

    def get(self, path, **kwargs): ...
    def post(self, path, **kwargs): ...
    def put(self, path, **kwargs): ...
    def delete(self, path, **kwargs): ...
```

## 认证模块

### common/auth.py

```python
class AuthManager:
    def __init__(self, http_client, config):
        self.client = http_client
        self.config = config
        self._token = None

    def login(self):
        """登录获取 token，自动缓存"""
        resp = self.client.post(self.config['login_url'], json={...})
        self._token = resp.json()['token']
        self.client.set_token(self._token)
        return self._token

    def get_token(self):
        """获取 token，未登录则自动登录"""
        if not self._token:
            self.login()
        return self._token
```

## 测试数据管理

### data/user/login.yaml 示例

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
    password: "wrong"
  expected:
    status_code: 200
    json:
      code: 1001
      message: "密码错误"

# 参数化测试
test_login_params:
  - { username: "user1", password: "pass1", expect_code: 0 }
  - { username: "user2", password: "pass2", expect_code: 0 }
  - { username: "",      password: "pass",  expect_code: 1002 }
```

### 数据加载 common/utils.py

```python
def load_yaml(file_path):
    """加载 YAML 文件，支持环境变量替换"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    content = replace_env_vars(content)
    return yaml.safe_load(content)

def get_test_data(module, case_name):
    """获取指定模块和用例的测试数据"""
    data = load_yaml(f'data/{module}.yaml')
    return data.get(case_name)
```

## Fixtures

### conftest.py

```python
import pytest

@pytest.fixture(scope="session")
def config(request):
    """加载配置，支持命令行切换环境"""
    env = request.config.getoption("--env", default=None)
    return load_config(env)

@pytest.fixture(scope="session")
def http_client(config):
    """HTTP 客户端，会话级别复用"""
    client = HttpClient(config['base_url'])
    yield client
    client.close()

@pytest.fixture(scope="session")
def auth(http_client, config):
    """认证管理，自动登录"""
    auth_manager = AuthManager(http_client, config['auth'])
    auth_manager.login()
    return auth_manager

@pytest.fixture(scope="function")
def db(config):
    """数据库连接，用例级别"""
    if 'db' not in config:
        pytest.skip("未配置数据库")
    conn = MySQLClient(config['db'])
    yield conn
    conn.close()
```

## 测试用例示例

### testcases/test_user.py

```python
import allure
import pytest

@allure.feature("用户模块")
@allure.story("登录")
class TestLogin:

    @allure.title("正常登录")
    def test_login_success(self, http_client):
        data = get_test_data("user/login", "test_login_success")
        resp = http_client.post("/api/v1/login", json=data['request'])

        assert resp.status_code == data['expected']['status_code']
        assert resp.json()['code'] == data['expected']['json']['code']

    @allure.title("登录-参数化")
    @pytest.mark.parametrize("case", get_test_data("user/login", "test_login_params"))
    def test_login_parametrize(self, http_client, case):
        resp = http_client.post("/api/v1/login", json={
            "username": case['username'],
            "password": case['password']
        })
        assert resp.json()['code'] == case['expect_code']
```

## 数据库校验

### common/db_client.py

```python
import pymysql

class MySQLClient:
    def __init__(self, config):
        self.conn = pymysql.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

    def query(self, sql, params=None):
        """查询，返回字典列表"""
        with self.conn.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()

    def query_one(self, sql, params=None):
        """查询单条记录"""
        with self.conn.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()

    def execute(self, sql, params=None):
        """执行增删改"""
        with self.conn.cursor() as cursor:
            result = cursor.execute(sql, params)
            self.conn.commit()
            return result

    def close(self):
        self.conn.close()
```

## Allure 报告

请求/响应自动附加到报告：

```python
import allure

def request(self, method, path, **kwargs):
    resp = self.session.request(method, url, **kwargs)

    allure.attach(
        json.dumps({"method": method, "url": url, "body": kwargs.get('json')}, indent=2),
        name="请求详情",
        attachment_type=allure.attachment_type.JSON
    )
    allure.attach(
        resp.text,
        name="响应内容",
        attachment_type=allure.attachment_type.JSON
    )
    return resp
```

## Jenkins 集成

### pytest.ini

```ini
[pytest]
addopts = -v --alluredir=reports/allure-results
testpaths = testcases
markers =
    smoke: 冒烟测试
    regression: 回归测试
```

### Jenkinsfile

```groovy
pipeline {
    agent any

    parameters {
        choice(name: 'ENV', choices: ['test', 'dev', 'prod'], description: '运行环境')
        choice(name: 'MARKER', choices: ['smoke', 'regression', 'all'], description: '用例标签')
    }

    stages {
        stage('安装依赖') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }

        stage('运行测试') {
            steps {
                script {
                    def marker = params.MARKER == 'all' ? '' : "-m ${params.MARKER}"
                    sh "pytest --env=${params.ENV} ${marker} --alluredir=reports/allure-results"
                }
            }
        }
    }

    post {
        always {
            allure includeProperties: false,
                   results: [[path: 'reports/allure-results']]
        }
    }
}
```

## 并发执行

### 依赖

```
pytest-xdist>=3.3.0
```

### 使用方式

```bash
# 顺序执行（默认）
pytest

# 并发执行（4个进程）
pytest -n 4

# 自动匹配 CPU 核心数
pytest -n auto
```

### 串行标记

```python
@pytest.mark.serial
def test_must_run_alone():
    ...
```

## 运行命令

```bash
# 本地运行
pytest                           # 全部用例
pytest -m smoke                  # 仅冒烟
pytest --env=dev                 # 指定环境
pytest -n 4                      # 并发执行
pytest --alluredir=./results     # 指定报告目录

# 查看报告
allure serve reports/allure-results
```

## 依赖清单

### requirements.txt

```
requests>=2.28.0
pytest>=7.4.0
pytest-xdist>=3.3.0
allure-pytest>=2.13.0
PyYAML>=6.0
pymysql>=1.1.0
```
