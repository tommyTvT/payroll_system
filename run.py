#!/usr/bin/env python3
"""
工资管理系统启动文件
"""
from app.factory import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)