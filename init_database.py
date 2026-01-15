# -*- coding: utf-8 -*-
"""
数据库初始化脚本
"""
import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import DatabaseManager
import config

def main():
    print("正在初始化数据库...")
    print(f"数据库路径: {config.DATABASE_PATH}")
    
    # 确保目录存在
    os.makedirs(os.path.dirname(config.DATABASE_PATH), exist_ok=True)
    
    # 初始化数据库
    db = DatabaseManager(config.DATABASE_PATH)
    
    print("数据库初始化完成！")
    print(f"示例传感器数量: {len(db.get_all_sensors())}")
    
    # 显示示例数据
    print("\n示例传感器数据:")
    for sensor in db.get_all_sensors():
        print(f"  - {sensor['sensor_id']}: {sensor['model']} (灵敏度: {sensor['sensitivity']})")
    
    db.close()

if __name__ == "__main__":
    main()
