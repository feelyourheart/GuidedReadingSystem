#!/usr/bin/env python3
import uvicorn
import sys
import os

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    from app.main import app
    uvicorn.run(app, host="0.0.0.0", port=3030, log_level="info")
