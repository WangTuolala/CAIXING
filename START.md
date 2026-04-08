# 跨模态图文检索系统 - 启动指南

## 项目简介

基于 Chinese-CLIP 的中文跨模态图文智能检索系统，支持：
- 📝 以文搜图 - 输入文本描述，检索匹配图像
- 📄 以图搜文 - 上传图像，检索关联文本
- 🖼️ 以图搜图 - 上传图像，查找相似图像

---

## 快速启动

### 1. 启动后端

```bash
cd C:\Users\Administrator\PycharmProjects\CAIXING\backend
python main.py
```

后端运行地址: http://127.0.0.1:8000

### 2. 启动前端

```bash
cd C:\Users\Administrator\PycharmProjects\CAIXING\frontend
npm run dev
```

前端运行地址: http://localhost:5173

---

## API 文档

后端启动后访问: http://127.0.0.1:8000/docs

---

## 测试账号

- 用户名: `demo`
- 密码: `demo123`

**注意**: 如果登录失败，需要手动创建用户：

```bash
cd C:\Users\Administrator\PycharmProjects\CAIXING\backend

python -c "
import sys
sys.path.insert(0, '.')
from passlib.context import CryptContext
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base, engine
from app.models.user import User

Base.metadata.create_all(bind=engine)
Session = sessionmaker(bind=engine)
db = Session()

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
user = User(
    username='demo',
    password_hash=pwd_context.hash('demo123'),
    nickname='Demo',
    is_active=True,
    is_admin=False
)
db.add(user)
db.commit()
print('User created')
"
```

---

## 目录结构

```
CAIXING/
├── backend/           # 后端服务
│   ├── app/
│   │   ├── api/      # API 路由
│   │   ├── core/     # 核心配置
│   │   ├── models/   # 数据模型
│   │   ├── schemas/  # Pydantic 模型
│   │   └── services/ # 业务逻辑
│   ├── main.py       # 入口文件
│   └── requirements.txt
├── frontend/         # 前端项目
│   ├── src/
│   │   ├── views/    # 页面组件
│   │   ├── router/   # 路由配置
│   │   └── utils/    # 工具函数
│   └── package.json
├── data/             # 数据存储
├── README.md         # 项目说明
└── START.md          # 本文件
```

---

## 常见问题

### 1. 登录返回 401/500
- 尝试手动创建用户（见上文）

### 2. 模型下载失败
- 系统支持懒加载，搜索功能在模型下载后可用
- 可使用国内镜像: `HF_HUB_URL=https://hf-mirror.com`

### 3. 前端无法连接后端
- 检查后端是否运行在 http://127.0.0.1:8000
- 检查前端 api.js 中的 baseURL 配置

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI + SQLAlchemy |
| 前端 | Vue3 + Element Plus |
| 深度学习 | PyTorch + Chinese-CLIP |
| 向量检索 | FAISS |

---

## 开发命令

```bash
# 安装后端依赖
pip install -r backend/requirements.txt

# 安装前端依赖
cd frontend
npm install

# 前端构建生产版本
npm run build
```
