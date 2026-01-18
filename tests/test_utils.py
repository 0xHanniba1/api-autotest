import os
import tempfile
import pytest


class TestLoadYaml:
    def test_load_yaml_basic(self):
        """测试基本 YAML 加载"""
        from common.utils import load_yaml

        tmp_file = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
                f.write("name: test\nvalue: 123")
                f.flush()
                tmp_file = f.name

            result = load_yaml(tmp_file)
            assert result['name'] == 'test'
            assert result['value'] == 123
        finally:
            if tmp_file and os.path.exists(tmp_file):
                os.unlink(tmp_file)

    def test_load_yaml_with_env_var(self):
        """测试环境变量替换"""
        from common.utils import load_yaml

        os.environ['TEST_VAR'] = 'secret_value'
        tmp_file = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
                f.write("password: ${TEST_VAR}")
                f.flush()
                tmp_file = f.name

            result = load_yaml(tmp_file)
            assert result['password'] == 'secret_value'
        finally:
            if tmp_file and os.path.exists(tmp_file):
                os.unlink(tmp_file)
            if 'TEST_VAR' in os.environ:
                del os.environ['TEST_VAR']


class TestReplaceEnvVars:
    def test_replace_single_var(self):
        """测试单个环境变量替换"""
        from common.utils import replace_env_vars

        os.environ['MY_VAR'] = 'hello'
        try:
            result = replace_env_vars("value: ${MY_VAR}")
            assert result == "value: hello"
        finally:
            if 'MY_VAR' in os.environ:
                del os.environ['MY_VAR']

    def test_replace_multiple_vars(self):
        """测试多个环境变量替换"""
        from common.utils import replace_env_vars

        os.environ['VAR1'] = 'aaa'
        os.environ['VAR2'] = 'bbb'
        try:
            result = replace_env_vars("${VAR1}-${VAR2}")
            assert result == "aaa-bbb"
        finally:
            if 'VAR1' in os.environ:
                del os.environ['VAR1']
            if 'VAR2' in os.environ:
                del os.environ['VAR2']

    def test_missing_env_var_unchanged(self):
        """测试未定义的环境变量保持原样"""
        from common.utils import replace_env_vars

        result = replace_env_vars("${UNDEFINED_VAR}")
        assert result == "${UNDEFINED_VAR}"
