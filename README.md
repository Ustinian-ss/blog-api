# blog-api

轻量级博客系统后端：FastAPI + SQLAlchemy 2.0 + JWT，支持文章、分类、标签、评论、用户，以及 Markdown 渲染与 XSS 清理。

> 配套前端是 Hexo 静态博客 [onceblog](https://github.com/Ustinian-ss/onceblog)；这个仓库是可独立部署的 REST API 后端。

## 功能

- **认证**：注册 / 登录 / 刷新令牌（JWT，access 15 分钟、refresh 7 天），刷新令牌只接受请求体，不走 URL
- **文章**：CRUD、分页列表、草稿隔离（匿名不可见，作者只看自己的草稿）
- **分类 / 标签 / 评论**：CRUD；评论支持登录用户与匿名（匿名必须填昵称）、回复嵌套、审核、计数只算已审核评论
- **权限**：分类 / 标签写操作、用户列表仅管理员；公开接口不返回邮箱等隐私字段
- **内容安全**：Markdown 渲染后经 `nh3` 清理 XSS；中文标题自动生成 slug，重名自动加后缀
- **启动校验**：`DEBUG=False` 时若仍使用默认 `SECRET_KEY` 直接 fail-fast，避免伪造 JWT

## 快速开始

```bash
python -m venv .venv
.\.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Linux/macOS: cp .env.example .env
uvicorn app.main:app --reload
```

- API 根路径：`/api/v1`
- 交互式文档：<http://127.0.0.1:8000/docs>（仅 `DEBUG=True` 时开放）
- 健康检查：`GET /health`

环境变量见 [`.env.example`](.env.example)：数据库地址、JWT 密钥与有效期、上传限制、CORS 等。

## 测试

```bash
pytest
```

32 个用例，使用内存 SQLite（`StaticPool` 共享连接），覆盖认证、权限、草稿隔离、XSS 清理、评论审核与计数等。目前全绿。

## 目录结构

```
app/
├─ api/v1/        路由：auth / users / posts / categories / tags / comments
├─ core/          安全（JWT、密码哈希）、异常
├─ models/        SQLAlchemy 模型
├─ repositories/  数据访问层
├─ services/      业务逻辑层
├─ schemas/       Pydantic 模型
└─ utils/         Markdown 清理、slug 生成
tests/            pytest 用例
blog_system_architecture.md   完整架构设计（含 ER 图与接口设计）
```

## 已知边界

- 默认用 SQLite，生产建议切 PostgreSQL（改 `DATABASE_URL`）
- 上传目录 `uploads/` 与 `*.db` 不入库（含用户哈希与邮箱）
- 没有内置限流与验证码，公网部署前请自行加反向代理限流

## 许可

MIT，见 [LICENSE](LICENSE)。
