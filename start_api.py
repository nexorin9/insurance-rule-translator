#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""启动医保规则翻译系统 API 服务"""
import os
import sys

# 添加项目根目录到 Python 路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from insurance_translator.api.main import start_server

if __name__ == "__main__":
    print("=" * 50)
    print("医保规则翻译系统 - API 服务")
    print("=" * 50)
    print("API 文档: http://localhost:8000/docs")
    print("启动中...")
    print()
    start_server(host="0.0.0.0", port=8000)