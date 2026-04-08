# 跨模态图文智能检索系统

基于 Chinese-CLIP 的中文跨模态图文智能检索系统

## 功能特性

- 📝 **以文搜图** - 输入文本描述，检索匹配图像
- 📄 **以图搜文** - 上传图像，检索关联文本描述  
- 🖼️ **以图搜图** - 上传图像，查找相似图像
- 👤 **用户管理** - 注册、登录、个人资料
- 📜 **历史记录** - 查看搜索历史
- ⭐ **收藏夹** - 收藏喜欢的图文

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI + SQLAlchemy |
| 前端 | Vue3 + Element Plus |
| 深度学习 | PyTorch + Chinese-CLIP |
| 向量检索 | FAISS |
| 数据库 | SQLite |

## 快速启动

### 1. 安装依赖

```bash
# 后端依赖
cd backend
pip install -r requirements.txt

# 前端依赖
cd ../frontend
npm install
```

### 2. 启动服务

```bash
# 终端1: 启动后端
cd backend
python main.py
# 后端: http://127.0.0.1:8000

# 终端2: 启动前端
cd frontend
npm run dev
# 前端: http://localhost:5173
```

### 3. 测试账号

- 用户名: `demo`
- 密码: `demo123`

## API 文档

后端启动后访问: http://127.0.0.1:8000/docs

## 项目结构

```
CAIXING/
├── backend/           # 后端服务
│   ├── app/
│   │   ├── api/      # API 路由 (auth, search)
│   │   ├── core/     # 核心配置 (config, database, security)
│   │   ├── models/   # 数据模型
│   │   ├── schemas/  # Pydantic 模型
│   │   └── services/  # 业务逻辑 (clip_service, faiss_service)
│   ├── main.py       # 入口文件
│   └── requirements.txt
├── frontend/         # 前端项目
│   ├── src/
│   │   ├── views/    # 页面组件 (Home, Login, Register, Search, History, Favorites, Profile)
│   │   ├── router/   # 路由配置
│   │   ├── utils/    # 工具函数 (api)
│   │   └── App.vue   # 主组件
│   └── package.json
└── README.md         # 本文件
```

## 常见问题

### 1. 登录失败
如果登录失败，手动创建用户:
```bash
cd backend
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
user = User(username='demo', password_hash=pwd_context.hash('demo123'), nickname='Demo', is_active=True)
db.add(user); db.commit()
print('User created')
"
```

### 2. 模型下载失败
搜索功能需要下载 Chinese-CLIP 模型。如遇网络问题，可尝试:
- 使用国内镜像: `HF_HUB_URL=https://hf-mirror.com`
- 或手动下载模型文件到 HuggingFace 缓存目录

### 3. 前端无法连接后端
检查后端是否运行在 http://127.0.0.1:8000

## 开发说明

- 前端修改代码后自动热更新
- 后端修改代码后自动重载 (debug 模式)
- 模型在首次使用时懒加载

## 许可证

MIT
