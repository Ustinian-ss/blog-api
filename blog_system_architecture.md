# Python博客系统架构设计

## 1. 系统概述

一个轻量级、可扩展的博客系统，支持文章管理、分类标签、用户认证和评论功能。采用前后端分离架构。

## 2. 技术栈选择

### 后端
- **框架**: FastAPI (异步高性能，自动API文档)
- **ORM**: SQLAlchemy 2.0 + Alembic (数据库迁移)
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **认证**: JWT (python-jose) + OAuth2
- **缓存**: Redis (可选，用于缓存热点文章)
- **搜索**: Whoosh / Elasticsearch (可选，全文搜索)

### 前端
- **框架**: Jinja2模板 (传统方案) 或 React + TypeScript (前后端分离)
- **样式**: Bootstrap 5 / Tailwind CSS
- **富文本编辑器**: Markdown (marked.js) + CodeMirror

## 3. 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        客户端层                               │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌──────────┐ │
│  │  浏览器    │  │  移动端    │  │  API客户端 │  │  RSS阅读器│ │
│  └─────┬─────┘  └─────┬─────┘  └─────┬─────┘  └────┬─────┘ │
├────────┼───────────────┼───────────────┼─────────────┼───────┤
│        └───────────────┼───────────────┼─────────────┘       │
│                        ▼               ▼                     │
│  ┌────────────────────────────────────────────────────────┐   │
│  │                    Nginx 反向代理                        │   │
│  │              (负载均衡 + SSL + 静态资源)                  │   │
│  └──────────────────────┬─────────────────────────────────┘   │
├─────────────────────────┼─────────────────────────────────────┤
│                         ▼                                     │
│  ┌────────────────────────────────────────────────────────┐   │
│  │                   FastAPI 应用层                        │   │
│  │                                                        │   │
│  │  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐  │   │
│  │  │ 认证中间件    │  │  路由层      │  │  依赖注入    │  │   │
│  │  │ (JWT验证)    │  │  (API路由)   │  │  (依赖管理)  │  │   │
│  │  └──────┬──────┘  └──────┬───────┘  └──────┬───────┘  │   │
│  │         └────────────────┼─────────────────┘           │   │
│  │                         ▼                             │   │
│  │  ┌────────────────────────────────────────────────┐   │   │
│  │  │              业务逻辑层 (Service)                │   │   │
│  │  │  文章服务 | 用户服务 | 评论服务 | 分类服务        │   │   │
│  │  └──────────────────────┬─────────────────────────┘   │   │
│  │                         ▼                             │   │
│  │  ┌────────────────────────────────────────────────┐   │   │
│  │  │              数据访问层 (Repository)             │   │   │
│  │  │          SQLAlchemy ORM + Repository模式        │   │   │
│  │  └──────────────────────┬─────────────────────────┘   │   │
│  └─────────────────────────┼─────────────────────────────┘   │
├───────────────────────────┼───────────────────────────────────┤
│                           ▼                                   │
│  ┌────────────────────────────────────────────────────────┐   │
│  │                    数据存储层                            │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐│   │
│  │  │ SQLite/  │  │  Redis   │  │ 文件系统  │  │ Elastic│  │   │
│  │  │PostgreSQL│  │  (缓存)   │  │(图片上传) │  │ search│  │   │
│  │  └──────────┘  └──────────┘  └──────────┘  └────────┘│   │
│  └────────────────────────────────────────────────────────┘   │
└───────────────────────────────────────────────────────────────┘
```

## 4. 数据库模型设计 (ER图)

### 4.1 用户表 (User)
```
┌─────────────────────┐
│        User         │
├─────────────────────┤
│ id (PK)             │
│ username (唯一)      │
│ email (唯一)         │
│ password_hash       │
│ display_name        │
│ bio (个人简介)       │
│ avatar_url          │
│ role (admin/user)   │
│ is_active           │
│ created_at          │
│ updated_at          │
└────────┬────────────┘
         │ 1
         │
         │ *
┌────────┴────────────┐
│       Post          │
├─────────────────────┤
│ id (PK)             │
│ title               │
│ slug (URL别名,唯一)  │
│ content (Markdown)  │
│ content_html        │
│ excerpt (摘要)      │
│ cover_image         │
│ status (draft/published)│
│ view_count          │
│ is_top (置顶)       │
│ allow_comment       │
│ published_at        │
│ created_at          │
│ updated_at          │
│ user_id (FK)        │
│ category_id (FK)    │
└────────┬────────────┘
         │ *
         │
         │ *
┌────────┴────────────┐
│      Comment        │
├─────────────────────┤
│ id (PK)             │
│ content             │
│ author_name         │
│ author_email        │
│ is_approved         │
│ created_at          │
│ post_id (FK)        │
│ parent_id (FK,自引用)│
│ user_id (FK,可为空)  │
└─────────────────────┘
```

### 4.2 文章-标签关联
```
┌──────────────┐     ┌──────────────────┐     ┌──────────────┐
│    Post      │     │  PostTag (关联表) │     │    Tag       │
├──────────────┤     ├──────────────────┤     ├──────────────┤
│ id (PK)      │────>│ post_id (FK)     │<────│ id (PK)      │
│ ...          │     │ tag_id (FK)      │     │ name (唯一)   │
└──────────────┘     └──────────────────┘     │ slug         │
                                               │ created_at   │
                                               └──────────────┘

┌──────────────────┐
│    Category      │
├──────────────────┤
│ id (PK)          │
│ name (唯一)      │
│ slug             │
│ description      │
│ parent_id (FK)   │  <-- 自引用，支持多级分类
│ order (排序)     │
│ created_at       │
└──────────────────┘
```

## 5. API接口设计

### 5.1 认证模块
| 方法 | 端点 | 描述 |
|------|------|------|
| POST | /api/auth/register | 用户注册 |
| POST | /api/auth/login | 用户登录 |
| POST | /api/auth/logout | 退出登录 |
| POST | /api/auth/refresh | 刷新Token |
| GET  | /api/auth/me | 获取当前用户信息 |
| PUT  | /api/auth/me | 更新当前用户信息 |

### 5.2 文章模块
| 方法 | 端点 | 描述 |
|------|------|------|
| GET  | /api/posts | 获取文章列表 (分页、搜索、过滤) |
| GET  | /api/posts/{slug} | 获取文章详情 |
| POST | /api/posts | 创建文章 (需认证) |
| PUT  | /api/posts/{id} | 更新文章 (需认证) |
| DELETE | /api/posts/{id} | 删除文章 (需认证) |
| GET  | /api/posts/{id}/comments | 获取文章评论 |
| POST | /api/posts/{id}/like | 点赞/取消点赞 |

### 5.3 分类与标签
| 方法 | 端点 | 描述 |
|------|------|------|
| GET  | /api/categories | 获取分类列表 |
| POST | /api/categories | 创建分类 (需管理员) |
| GET  | /api/tags | 获取标签列表 |
| GET  | /api/tags/{slug}/posts | 获取标签下的文章 |

### 5.4 评论模块
| 方法 | 端点 | 描述 |
|------|------|------|
| GET  | /api/comments | 获取评论列表 (需管理员) |
| POST | /api/comments | 发表评论 |
| DELETE | /api/comments/{id} | 删除评论 (需认证) |

### 5.5 前端页面路由
| 路径 | 描述 |
|------|------|
| / | 首页 (文章列表) |
| /post/{slug} | 文章详情页 |
| /category/{slug} | 分类页面 |
| /tag/{slug} | 标签页面 |
| /archive | 归档页面 |
| /about | 关于页面 |
| /admin | 管理后台 |

## 6. 项目目录结构

```
blog_system/
├── app/                          # 应用主目录
│   ├── __init__.py
│   ├── main.py                   # FastAPI 应用入口
│   ├── config.py                 # 配置文件
│   ├── dependencies.py           # 依赖注入
│   │
│   ├── api/                      # API 路由层
│   │   ├── __init__.py
│   │   ├── v1/                   # API v1 版本
│   │   │   ├── __init__.py
│   │   │   ├── auth.py          # 认证相关路由
│   │   │   ├── posts.py         # 文章路由
│   │   │   ├── comments.py      # 评论路由
│   │   │   ├── categories.py    # 分类路由
│   │   │   ├── tags.py          # 标签路由
│   │   │   └── users.py         # 用户管理路由
│   │   └── deps.py              # API 层依赖
│   │
│   ├── models/                   # SQLAlchemy 模型
│   │   ├── __init__.py
│   │   ├── base.py              # 基类模型
│   │   ├── user.py              # 用户模型
│   │   ├── post.py              # 文章模型
│   │   ├── category.py          # 分类模型
│   │   ├── tag.py               # 标签模型
│   │   └── comment.py           # 评论模型
│   │
│   ├── schemas/                  # Pydantic 数据模型 (请求/响应)
│   │   ├── __init__.py
│   │   ├── user.py              
│   │   ├── post.py              
│   │   ├── comment.py           
│   │   ├── category.py          
│   │   └── tag.py               
│   │
│   ├── services/                 # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── auth_service.py      # 认证服务
│   │   ├── post_service.py      # 文章服务
│   │   ├── comment_service.py   # 评论服务
│   │   ├── category_service.py  # 分类服务
│   │   └── tag_service.py       # 标签服务
│   │
│   ├── repositories/            # 数据访问层 (Repository模式)
│   │   ├── __init__.py
│   │   ├── base.py              # 基础CRUD
│   │   ├── user_repo.py
│   │   ├── post_repo.py
│   │   └── comment_repo.py
│   │
│   ├── core/                     # 核心功能
│   │   ├── __init__.py
│   │   ├── security.py          # JWT、密码哈希
│   │   ├── exceptions.py        # 自定义异常
│   │   └── pagination.py        # 分页工具
│   │
│   ├── utils/                    # 工具函数
│   │   ├── __init__.py
│   │   ├── markdown.py          # Markdown 渲染
│   │   ├── slugify.py           # URL 别名生成
│   │   └── cache.py             # Redis 缓存工具
│   │
│   └── templates/               # Jinja2 模板 (传统方案)
│       ├── base.html
│       ├── index.html
│       ├── post.html
│       ├── category.html
│       ├── archive.html
│       └── admin/
│           ├── dashboard.html
│           ├── posts.html
│           └── comments.html
│
├── alembic/                     # 数据库迁移
│   ├── env.py
│   ├── versions/
│   └── alembic.ini
│
├── static/                      # 静态文件
│   ├── css/
│   ├── js/
│   └── images/
│
├── tests/                       # 单元测试
│   ├── __init__.py
│   ├── conftest.py             # 测试配置
│   ├── test_api/
│   │   ├── test_auth.py
│   │   ├── test_posts.py
│   │   └── test_comments.py
│   └── test_services/
│       ├── test_post_service.py
│       └── test_auth_service.py
│
├── uploads/                     # 上传文件目录
├── logs/                        # 日志文件
├── .env                         # 环境变量
├── .env.example                 # 环境变量示例
├── requirements.txt             # Python 依赖
├── Dockerfile                   # Docker 构建文件
├── docker-compose.yml           # Docker 编排
├── Makefile                     # 常用命令
└── README.md                    # 项目说明
```

## 7. 关键依赖 (requirements.txt)

```
fastapi==0.104.0
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
alembic==1.13.0
pydantic==2.5.0
pydantic-settings==2.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
python-slugify==8.0.1
markdown==3.5.1
Pygments==2.17.2  # 代码高亮
jinja2==3.1.2
aiofiles==23.2.1
Pillow==10.1.0    # 图片处理
redis==5.0.1      # 可选

# 开发依赖
httpx==0.25.2     # 异步HTTP客户端(测试)
pytest==7.4.3
pytest-asyncio==0.21.1
coverage==7.3.2
```

## 8. 核心功能流程

### 8.1 文章发布流程
```
用户编写(富文本/MD) 
    → 前端预览(实时渲染)
    → 保存草稿 (status=draft)
    → 最终发布 (status=published)
        → 生成HTML缓存
        → 生成RSS Feed
        → 发送Webhook通知 (可选)
```

### 8.2 认证授权流程
```
用户登录 → JWT Access Token (15min) + Refresh Token (7天)
    → 访问API时携带Bearer Token
    → 中间件验证Token → 提取用户信息
    → 权限检查 (RBAC: admin/user)
```

### 8.3 缓存策略
```
- 文章列表: Redis缓存分页数据 (TTL: 5min)
- 热点文章: 缓存前100篇 (LRU策略)
- 分类/标签: 缓存全量数据 (TTL: 1h)
- 访问计数: 异步写入DB (批量更新)
```

## 9. 安全考虑

- **密码安全**: bcrypt哈希存储
- **XSS防护**: Markdown渲染时过滤HTML标签 (bleach库)
- **CSRF保护**: 使用CSRF Token (前后端分离可免除)
- **SQL注入**: ORM自动参数化查询
- **速率限制**: 使用slowapi限制请求频率
- **文件上传**: 限制文件类型和大小，重命名存储
- **HTTPS**: 生产环境强制HTTPS

## 10. 部署架构

```
                        ┌──────────────┐
                        │   Nginx      │
                        │  (80/443)    │
                        └──────┬───────┘
                               │
                  ┌────────────┼────────────┐
                  │            │            │
             ┌────┴───┐  ┌────┴───┐  ┌────┴───┐
             │ Uvicorn│  │ Uvicorn│  │ Uvicorn│  (多进程/容器)
             └────┬───┘  └────┬───┘  └────┬───┘
                  │            │            │
                  └────────────┼────────────┘
                               │
                        ┌──────┴───────┐
                        │  PostgreSQL  │
                        └──────────────┘
```

## 11. 扩展性设计

- **插件系统**: 支持钩子(Hook)扩展 (如: SEO优化、Sitemap生成)
- **主题系统**: Jinja2模板继承 + 自定义主题包
- **多语言**: i18n国际化支持
- **API版本**: URL前缀版本控制 (/api/v1/, /api/v2/)
- **事件驱动**: 使用消息队列处理异步任务 (发送邮件、生成RSS)