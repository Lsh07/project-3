"""One-off helper used to create the demo users and posts for the fixture.

Usage: python scripts/seed_demo.py
"""
import os
import sys
from datetime import datetime

import django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Blog.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone

from blogs.models import BlogPost

User = get_user_model()

USERS = [
    ('admin', 'admin@example.com', 'AdminDemo2026!', True),
    ('alice', 'alice@example.com', 'AliceDemo2026!', False),
    ('bob', 'bob@example.com', 'BobDemo2026!', False),
]

POSTS = [
    ('alice', '从零开始：用 Django 搭一个博客', '''今天开始做第 19 章的博客小项目。

先创建项目 Blog 和应用 blogs，再定义 BlogPost 模型：title 用 CharField，text 用 TextField，date_added 用 DateTimeField(auto_now_add=True)。写模型的时候顺手把 __str__ 和 Meta.ordering 一起写好，后面调试会省很多事。

迁移之后用 admin 后台发了两篇短文，确认字段和排序都符合预期。''', datetime(2026, 11, 28, 9, 15)),
    ('bob', 'MVT 到底是怎么跑起来的', '''把一次请求拆开看，Django 的路径其实很固定：URLconf 匹配到视图，视图查询模型、组织上下文，最后交给模板渲染。

我习惯先在 blogs/urls.py 里把路由命名，视图里统一用 reverse 或 {% url %}，这样以后改路径不会牵一发动全身。首页用 select_related('author') 一次性取出作者，避免在循环里反复查库。''', datetime(2026, 12, 2, 20, 40)),
    ('alice', '给博客加上登录和归属校验', '''第 19-5 题要求每篇文章都绑定作者，并且只有作者本人能编辑。

做法不复杂：给 BlogPost 加一个指向 User 的外键，发布视图用 login_required 保护，保存时把 request.user 写进 author。编辑视图里先取文章，再比较 post.author_id 和 request.user.id，不相等就直接抛 PermissionDenied，表单根本不会进入校验流程。

这样即使有人手工构造 POST 请求，也改不了别人的文章。''', datetime(2026, 12, 6, 10, 5)),
    ('admin', '项目提交前检查清单', '''提交之前再走一遍：README 是否说明了目录结构，依赖是否固定在 requirements.txt，数据库能否用 loaddata 还原，测试是否全部通过。

报告控制在 5 页以内，把任务、方法、结果截图和分析写清楚，比堆代码更有说服力。''', datetime(2026, 12, 9, 21, 30)),
]


def main():
    for username, email, password, is_super in USERS:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={'email': email, 'is_staff': is_super, 'is_superuser': is_super},
        )
        if created:
            user.set_password(password)
            user.save()
            print(f'created user {username}')

    for username, title, text, naive_dt in POSTS:
        author = User.objects.get(username=username)
        post, created = BlogPost.objects.get_or_create(
            title=title,
            defaults={'text': text, 'author': author},
        )
        if created:
            BlogPost.objects.filter(pk=post.pk).update(
                date_added=timezone.make_aware(naive_dt)
            )
            print(f'created post {title!r}')
        else:
            print(f'skipped existing post {title!r}')


if __name__ == '__main__':
    main()
