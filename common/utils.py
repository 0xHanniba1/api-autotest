"""工具函数模块"""
import os
import re
from pathlib import Path
from typing import Optional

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


def get_test_data(module: str, case_name: str = None) -> Optional[dict]:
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
