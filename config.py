# -*- coding: utf-8 -*-
"""
配置文件
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 模型配置 (faster-whisper)
WHISPER_MODEL_SIZE = "base"  # small, base, medium, large
WHISPER_MODEL_PATH = os.path.join(BASE_DIR, "models", f"whisper-{WHISPER_MODEL_SIZE}")

# 数据库配置
DATABASE_PATH = os.path.join(BASE_DIR, "data", "sensors.db")

# 音频配置
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_SIZE = 8000

# 表格列定义
TABLE_COLUMNS = [
    "测点编号",
    "转接电缆号",
    "采集通道",
    "传感器型号",
    "传感器编号",
    "传感器方向",
    "灵敏度"
]

# 加密配置
ENCRYPTION_KEY_FILE = os.path.join(BASE_DIR, "data", ".key")

# 导出配置
EXPORT_DIR = os.path.join(BASE_DIR, "exports")

# 确保目录存在
os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "models"), exist_ok=True)
os.makedirs(EXPORT_DIR, exist_ok=True)
