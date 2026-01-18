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
