# 离线语音录入表格生成器 - PC 版

## 系统要求
- **操作系统**: Windows 10/11 (推荐) 或 Windows 7 SP1+
- **Python**: 3.10+ (推荐 3.12)
- **内存**: 8GB+ RAM
- **存储**: 2GB 可用空间（模型约 1.5GB）
- **网络**: 首次运行需要下载模型（约 1.5GB）

## 安装步骤

### 1. 安装 Python 3.12
从 Python 官网下载最新版本并安装。

### 2. 安装依赖
```bash
cd pc_app
pip install -r requirements.txt
```

### 3. 初始化数据库
```bash
python init_database.py
```

### 4. 运行程序
```bash
python main.py
```

**首次运行会自动下载 Whisper 模型，可能需要几分钟，请耐心等待。**

## 功能说明
1. **语音录入**: 点击" 语音录入"按钮，录音 3 秒后自动识别
2. **自动填表**: 识别内容自动填入对应单元格
3. **智能排序**: 支持自然排序 (A1, A2, A10)
4. **预置匹配**: 传感器编号自动匹配灵敏度等信息
5. **数据加密**: 项目文件自动加密存储
6. **Excel 导出**: 支持导出为 .xlsx 格式

## 目录结构
```
pc_app/
├── main.py              # 主程序入口
├── config.py            # 配置文件
├── requirements.txt     # 依赖库
├── init_database.py     # 数据库初始化
├── run.bat             # 启动脚本
├── core/               # 核心模块
│   ├── asr_worker.py   # 语音识别 (faster-whisper)
│   ├── db_manager.py   # 数据库管理
│   ├── text_parser.py  # 文本解析
│   └── crypto_utils.py # 加密工具
├── ui/                 # 界面模块
│   ├── main_window.py  # 主窗口
│   └── table_widget.py # 表格组件
├── data/               # 数据文件（自动创建）
├── models/             # 模型文件（自动下载）
└── exports/            # 导出文件
