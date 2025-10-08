#!/usr/bin/env python3
"""
工资管理系统主入口文件
此文件已重构为模块化结构，请使用 run.py 启动应用
"""
import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from run import app

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)