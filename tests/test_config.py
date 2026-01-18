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
