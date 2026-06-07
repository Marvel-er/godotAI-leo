# Godot 游戏开发智能助手

一个基于 AI 的 Godot 游戏开发辅助平台，提供智能问答、代码生成、项目管理等功能。

## 项目结构

```
├── frontend/          # 前端官网 (Next.js)
├── admin-frontend/    # 管理后台 (Next.js)
├── backend/           # 后端 API (FastAPI + Supabase)
└── godot/             # Godot 源码参考
```

## 技术栈

- **前端**: Next.js 14, React 18, Tailwind CSS
- **后端**: Python FastAPI, SQLAlchemy, Supabase PostgreSQL
- **AI**: 支持多种 LLM 提供商（OpenAI, DeepSeek, 通义千问等）

## 本地开发

### 1. 后端

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

### 3. 管理后台

```bash
cd admin-frontend
npm install
npm run dev
```

## 部署

### Vercel (前端)

1. 在 [Vercel](https://vercel.com) 注册账号
2. 导入 `frontend/` 目录
3. 设置环境变量：
   - `NEXT_PUBLIC_API_URL`: 后端 API 地址

### Railway (后端)

1. 在 [Railway](https://railway.app) 注册账号
2. 导入 `backend/` 目录
3. 设置环境变量：
   - `DATABASE_URL`: Supabase 数据库连接字符串
   - `JWT_SECRET_KEY`: JWT 密钥
   - `DEBUG`: false

## 环境变量

### 后端 (.env)

```bash
DATABASE_URL=postgresql+asyncpg://postgres:password@host:5432/postgres
JWT_SECRET_KEY=your-secret-key
DEBUG=false
```

### 前端 (.env.local)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

## 功能特性

- 智能问答：基于 AI 的 Godot 开发问题解答
- 代码生成：自动生成 GDScript 代码
- 项目管理：上传和管理 Godot 项目
- 会员系统：支持会员等级和邀请码
- 管理后台：用户管理、数据统计

## 许可证

MIT License
