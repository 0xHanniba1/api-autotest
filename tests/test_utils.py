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
