"""Vercel Serverless Function entry point for FastAPI backend"""
import sys
import os

# 确保 app 模块可导入
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
