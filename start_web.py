#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""启动医保规则翻译系统 Web 前端静态文件服务"""
import os
import sys
import http.server
import socketserver

# 项目根目录
project_root = os.path.dirname(os.path.abspath(__file__))
web_public_path = os.path.join(project_root, 'web', 'public')

# 确保 web/public 目录存在
if not os.path.exists(web_public_path):
    print(f"错误: Web 目录不存在 - {web_public_path}")
    sys.exit(1)

# 设置端口
PORT = 8080

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """自定义 HTTP 处理器，添加默认索引文件支持"""

    def end_headers(self):
        # 添加 CORS 头
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def do_GET(self):
        """处理 GET 请求"""
        # 如果请求根路径，返回 index.html
        if self.path == '/':
            self.path = '/index.html'
        return http.server.SimpleHTTPRequestHandler.do_GET(self)


if __name__ == "__main__":
    os.chdir(web_public_path)

    print("=" * 50)
    print("医保规则翻译系统 - Web 前端")
    print("=" * 50)
    print(f"静态文件目录: {web_public_path}")
    print(f"访问地址: http://localhost:{PORT}")
    print()
    print("提示: 请先启动 API 服务 (python start_api.py)")
    print("-" * 50)

    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print(f"Web 服务已启动在 http://localhost:{PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n服务已停止")