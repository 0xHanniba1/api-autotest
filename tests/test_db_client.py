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
