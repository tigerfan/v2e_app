# -*- coding: utf-8 -*-
"""
主程序入口
"""
import sys
from PySide6.QtWidgets import QApplication
from ui import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("离线语音录入表格生成器")
    app.setOrganizationName("V2E")
    
    # 设置样式
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
