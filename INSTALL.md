# Windows 环境安装指南

## 前置要求

### 1. 安装 Python 3.12
从 Python 官网下载 Python 3.12.x 安装包并安装。
- 下载地址: https://www.python.org/downloads/
- 选择: Windows installer (64-bit)
- 安装时勾选 "Add Python to PATH"

### 2. 安装依赖库

打开命令提示符（cmd）或 PowerShell，切换到项目目录：

```bash
cd e:\mycode\v2e\pc_app
```

安装依赖：

```bash
pip install -r requirements.txt
```

**注意事项**：
- 首次运行 `pip install` 可能需要几分钟，耐心等待
- 如果网络较慢，可能需要配置国内镜像源

### 3. 下载语音识别模型

Vosk 中文模型下载：

1. 访问: https://alphacephei.com/vosk/models
2. 下载 **vosk-model-cn-0.22** (约 120MB)
3. 解压到: `e:\mycode\v2e\pc_app\models\vosk-model-cn\`

最终目录结构应该是：
```
pc_app/
└── models/
    └── vosk-model-cn/
        ├── am/
        ├── graph/
        ├── conf/
        └── ...
```

### 4. 初始化数据库

```bash
python init_database.py
```

应该看到输出：
```
正在初始化数据库...
数据库路径: e:\mycode\v2e\pc_app\data\sensors.db
数据库初始化完成！
示例传感器数量: 5
```

## 运行程序

### 方法一：双击运行（推荐）
双击 `run.bat` 文件

### 方法二：命令行运行
```bash
python main.py
```

**首次运行注意事项**：
- 程序会自动下载 Whisper 语音模型（约 1.5GB）
- 下载过程可能需要 5-10 分钟，取决于网络速度
- 请保持网络连接稳定，不要中断下载

## 常见问题

### Q1: pip install 失败
**解决**：
- 检查 Python 版本：`python --version`
- 更新 pip：`python -m pip install --upgrade pip`
- 使用国内镜像：`pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

### Q2: 下载模型失败
**解决**：
- 检查网络连接
- 关闭代理软件（如 VPN）
- 重启程序，程序会自动重试下载

### Q3: 麦克风无法使用
**解决**：
- 在 Windows 设置中检查麦克风权限
- 确保麦克风未被其他程序占用
- 测试麦克风：右键音量图标 → 录音设备

### Q4: Excel 导出失败
**解决**：
- 确保安装了 openpyxl：`pip install openpyxl`
- 检查导出路径是否有写入权限

### Q5: 程序启动缓慢
**解决**：
- 这是正常现象，模型加载需要时间
- 后续启动会更快（模型已缓存）

## 硬件要求

- **CPU**: Intel Core i5 及以上（推荐 i7）
- **内存**: 8GB RAM 最低（推荐 16GB）
- **存储**: 3GB 可用空间
- **操作系统**: Windows 10/11 推荐，Windows 7 兼容但性能较差
- **网络**: 首次运行需要稳定网络下载模型

## 性能优化建议

1. **关闭后台程序**: 释放更多 CPU 和内存
2. **使用 SSD**: 模型加载更快
3. **高质量麦克风**: 提高语音识别准确率
4. **安静环境**: 减少背景噪音干扰

## 卸载

直接删除 `pc_app` 文件夹即可。模型文件会自动清理。
