# Blog — Python 课程小项目（19-1 / 19-5）

一个基于 **Django 5.2** 的极简博客系统，完成教材第 19 章的两个小项目：

- **19-1 Blog**：创建 `Blog` 项目与 `blogs` 应用，定义 `BlogPost` 模型（title、text、date_added），配置 admin 后台，首页按时间顺序展示全部文章，并提供新建、编辑文章的表单。
- **19-5 Protected Blog**：文章与用户绑定；所有人可公开阅读，只有登录用户能发布文章，且只有作者本人能编辑自己的文章（服务端在绑定表单之前校验归属）。

> 实验报告（LaTeX 源码与 PDF）位于 [`report/`](report/)。

---

## 1. 功能一览

| 功能 | 说明 | 访问权限 |
| --- | --- | --- |
| 文章列表 | 首页按 `date_added` 升序（时间先后）展示全部文章 | 公开 |
| 文章详情 | 展示标题、作者、发布时间与正文 | 公开 |
| 用户登录 / 退出 | 使用 Django 自带认证视图与登录模板 | 公开 |
| 发布文章 | `ModelForm` 校验标题、正文，自动写入当前用户为作者 | 需登录 |
| 编辑文章 | 作者本人可编辑，表单预填原内容 | 需登录 + 作者本人 |
| 管理后台 | `/admin/` 管理用户与文章，支持搜索、筛选、日期导航 | 超级用户 |
| 表单校验 | 标题非空、正文至少 10 个字符，错误提示显示在字段下方 | — |

访问控制规则：

1. 未登录用户访问 `/post/new/` 或 `/post/<id>/edit/` 会被重定向到登录页，并带上 `next` 参数。
2. 已登录用户尝试编辑他人文章时，视图在绑定表单**之前**抛出 `PermissionDenied`，返回 403 页面，数据库不会被修改。
3. 阅读列表和详情不需要登录。

---

## 2. 目录结构

```text
project-3/
├── manage.py
├── requirements.txt
├── README.md
├── Blog/                       # 项目配置
│   ├── settings.py             # 应用注册、模板目录、登录跳转、时区
│   ├── urls.py                 # admin / accounts / blogs 路由
│   ├── asgi.py
│   └── wsgi.py
├── blogs/                      # 博客应用
│   ├── models.py               # BlogPost：title, text, date_added, author
│   ├── admin.py                # BlogPostAdmin 后台配置
│   ├── forms.py                # BlogPostForm（新建/编辑共用）
│   ├── views.py                # home / post_detail / new_post / edit_post
│   ├── urls.py                 # 应用命名空间 blogs
│   ├── tests.py                # 12 个自动化测试
│   ├── migrations/
│   │   └── 0001_initial.py
│   ├── fixtures/
│   │   └── demo_data.json      # 演示用户与文章的固定数据
│   ├── static/blogs/style.css  # 页面样式
│   └── templates/blogs/
│       ├── base.html
│       ├── home.html
│       ├── post_detail.html
│       └── post_form.html
├── templates/
│   ├── registration/login.html
│   └── 403.html
├── scripts/                    # 复现辅助脚本
│   ├── seed_demo.py            # 重建演示用户与文章
│   └── evidence.py             # 生成访问控制矩阵与排序证据
└── report/                     # LaTeX 实验报告
    ├── main.tex
    └── main.pdf
```

数据模型 `BlogPost`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `title` | `CharField(max_length=200)` | 文章标题 |
| `text` | `TextField` | 正文 |
| `date_added` | `DateTimeField(auto_now_add=True)` | 发布时间，自动写入 |
| `author` | `ForeignKey(User, on_delete=CASCADE)` | 作者，`related_name="blog_posts"` |

`Meta.ordering = ['date_added']` 保证默认查询按时间先后排序。

---

## 3. 快速开始

环境要求：Python 3.10+（开发环境 Python 3.13.14）、Django 5.2。

```bash
# 1. 创建并激活虚拟环境
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据库
python manage.py migrate

# 4. 导入演示数据（3 个用户 + 4 篇文章）
python manage.py loaddata demo_data

# 5. 启动开发服务器
python manage.py runserver
```

浏览器访问 <http://127.0.0.1:8000/>。

演示账号（仅用于课程演示）：

| 用户名 | 密码 | 角色 |
| --- | --- | --- |
| `admin` | `AdminDemo2026!` | 超级用户，可进入 `/admin/` |
| `alice` | `AliceDemo2026!` | 普通用户，拥有 2 篇文章 |
| `bob` | `BobDemo2026!` | 普通用户，拥有 1 篇文章 |

如果没有导入演示数据，也可以自行创建超级用户：

```bash
python manage.py createsuperuser
```

---

## 4. 路由

| URL | 视图 | 说明 |
| --- | --- | --- |
| `/` | `blogs:home` | 全部文章（按时间先后） |
| `/post/<int:pk>/` | `blogs:post_detail` | 文章详情 |
| `/post/new/` | `blogs:new_post` | 新建文章（需登录） |
| `/post/<int:pk>/edit/` | `blogs:edit_post` | 编辑文章（需登录且为作者） |
| `/accounts/login/` | `login` | 登录 |
| `/accounts/logout/` | `logout` | 退出（POST） |
| `/admin/` | Django admin | 管理后台 |

---

## 5. 测试

```bash
python manage.py test blogs
```

共 12 个测试，覆盖：

- 首页/详情页公开可访问、文章按时间顺序展示；
- 未登录访问新建页会重定向到登录页；
- 登录用户发布文章后作者自动绑定；
- 作者可编辑自己的文章；
- 非作者编辑他人文章返回 403 且内容不变；
- 空标题、过短正文被表单拒绝；
- 编辑表单正确预填；
- 模型 `__str__`、`get_absolute_url`、摘要截断。

---

## 6. 复现实验与报告编译

报告中访问控制矩阵由脚本生成，可在还原演示数据后运行：

```bash
python scripts/evidence.py
```

若需要跳过 fixture、重新创建演示数据，可运行：

```bash
python scripts/seed_demo.py
```

报告使用 `report/main.tex`，中文排版依赖 XeLaTeX 与 `xeCJK`：

```bash
cd report
xelatex main.tex
xelatex main.tex
```

在 Overleaf 上编译时，将 Compiler 设置为 **XeLaTeX** 即可；模板已对 `Noto Serif CJK SC` 字体做存在性判断，本地 Windows 环境会自动回退到宋体。

---

## 7. 说明

- 仓库中的 `db.sqlite3` 不提交，数据库由迁移 + `demo_data` fixture 还原，保证可复现。
- 演示账号密码仅用于课程检查，请勿用于真实部署。
- 项目地址：<https://github.com/Lsh07/project-3>
