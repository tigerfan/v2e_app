# -*- coding: utf-8 -*-
"""
数据库管理模块
"""
import sqlite3
import re
from typing import Optional, List, Dict

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None
        self._init_database()
    
    def _init_database(self):
        """初始化数据库"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        cursor = self.conn.cursor()
        
        # 创建传感器信息表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sensor_id TEXT UNIQUE NOT NULL,
                model TEXT,
                sensitivity REAL,
                direction TEXT,
                cable_no TEXT,
                channel TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建测量记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS measurement_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_name TEXT,
                test_equipment TEXT,
                equipment_no TEXT,
                record_time TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建测量数据表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS measurement_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER,
                point_no TEXT,
                cable_no TEXT,
                channel TEXT,
                sensor_model TEXT,
                sensor_id TEXT,
                sensor_direction TEXT,
                sensitivity REAL,
                FOREIGN KEY (record_id) REFERENCES measurement_records(id)
            )
        ''')
        
        self.conn.commit()
        self._insert_sample_data()
    
    def _insert_sample_data(self):
        """插入示例传感器数据"""
        cursor = self.conn.cursor()
        
        sample_sensors = [
            ("S001", "PCB-356A15", 10.2, "X", "C01", "CH1", "高灵敏度加速度传感器"),
            ("S002", "PCB-356A15", 10.3, "Y", "C02", "CH2", "高灵敏度加速度传感器"),
            ("S003", "PCB-356A15", 10.1, "Z", "C03", "CH3", "高灵敏度加速度传感器"),
            ("S004", "PCB-352C33", 100.5, "X", "C04", "CH4", "通用加速度传感器"),
            ("S005", "PCB-352C33", 99.8, "Y", "C05", "CH5", "通用加速度传感器"),
        ]
        
        for sensor in sample_sensors:
            try:
                cursor.execute('''
                    INSERT OR IGNORE INTO sensors 
                    (sensor_id, model, sensitivity, direction, cable_no, channel, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', sensor)
            except sqlite3.IntegrityError:
                pass
        
        self.conn.commit()
    
    def find_sensor_by_id(self, sensor_id: str) -> Optional[Dict]:
        """根据传感器编号查找传感器信息"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM sensors WHERE sensor_id = ?
        ''', (sensor_id,))
        
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    def add_sensor(self, sensor_id: str, model: str = "", sensitivity: float = 0.0,
                   direction: str = "", cable_no: str = "", channel: str = "", notes: str = ""):
        """添加传感器信息"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO sensors 
            (sensor_id, model, sensitivity, direction, cable_no, channel, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (sensor_id, model, sensitivity, direction, cable_no, channel, notes))
        self.conn.commit()
    
    def get_all_sensors(self) -> List[Dict]:
        """获取所有传感器"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM sensors')
        return [dict(row) for row in cursor.fetchall()]
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
    
    @staticmethod
    def natural_sort_key(s: str):
        """自然排序键（支持 A1, A2, A10）"""
        return [int(text) if text.isdigit() else text.lower()
                for text in re.split('([0-9]+)', str(s))]
