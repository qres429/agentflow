# AgentFlow - AI智能工作流编排平台

<p align="center">
  <img src="https://img.shields.io/badge/Version-1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
</p>

AgentFlow 是一个AI驱动的智能工作流编排平台，支持通过自然语言或可视化方式创建自动化工作流。

## ✨ 特性

- **自然语言工作流创建** - 用自然语言描述需求，AI自动生成工作流
- **可视化编辑器** - 拖拽式节点编排，所见即所得
- **AI Agent节点** - 支持GPT-4、Claude-3等多种AI模型
- **丰富的节点类型** - 触发器、HTTP请求、条件判断、代码执行等
- **工作流模板** - 预置行业模板，快速开始
- **API开放平台** - RESTful API供外部调用
- **多租户支持** - 团队协作与权限管理

## 🛠 技术栈

### 后端
- FastAPI (Python)
- SQLAlchemy (ORM)
- PostgreSQL (数据库)
- Redis (缓存)
- OpenAI/Claude API

### 前端
- React 18
- TypeScript
- React Flow (可视化编辑器)
- TailwindCSS
- Zustand (状态管理)

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/qres429/agentflow.git
cd agentflow
```

### 2. 使用Docker启动

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### 3. 访问应用

- 前端: http://localhost:3000
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

### 4. 手动启动（开发模式）

#### 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 设置环境变量
export DATABASE_URL="postgresql://agentflow:agentflow_secret@localhost:5432/agentflow"
export REDIS_URL="redis://localhost:6379"
export OPENAI_API_KEY="your-api-key"

# 启动
uvicorn app.main:app --reload
```

#### 前端

```bash
cd frontend
npm install
npm run dev
```

## 📖 使用指南

### 创建工作流

1. 点击"新建工作流"或"AI创建"
2. 使用拖拽或自然语言构建流程
3. 配置每个节点的参数
4. 点击"保存"
5. 点击"执行"运行工作流

### 可用节点

| 节点 | 说明 |
|------|------|
| 触发器 | 手动/Webhook/定时触发 |
| AI Agent | 调用GPT/Claude处理内容 |
| HTTP请求 | 发送API请求 |
| 条件判断 | 根据条件分支 |
| 代码执行 | 执行Python代码 |
| 数据处理 | 数据转换/映射 |
| 输出 | 返回结果 |

## 📝 API

### 认证

```bash
# 注册
POST /api/v1/auth/register
# 登录
POST /api/v1/auth/login
```

### 工作流

```bash
# 创建工作流
POST /api/v1/workflows
# 获取列表
GET /api/v1/workflows
# 执行工作流
POST /api/v1/workflows/execute
# 自然语言创建
POST /api/v1/workflows/nl2workflow
```

详细API文档请访问 `/docs`

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 License

MIT License
