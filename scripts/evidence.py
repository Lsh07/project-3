"""Generate a small, reproducible access-control evidence table for the report."""
import os
import sys

import django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Blog.settings')
django.setup()

from django.test import Client
from django.test.utils import override_settings

from blogs.models import BlogPost


def status(client, method, url, data=None):
    response = getattr(client, method)(url, data or {})
    return response.status_code, response


def main():
    with override_settings(ALLOWED_HOSTS=['*']):
        alice_post = BlogPost.objects.filter(author__username='alice').first()
        bob_post = BlogPost.objects.filter(author__username='bob').first()

        anon = Client()
        alice = Client()
        assert alice.login(username='alice', password='AliceDemo2026!')
        bob = Client()
        assert bob.login(username='bob', password='BobDemo2026!')
        root = Client()
        assert root.login(username='admin', password='AdminDemo2026!')

        print('Endpoint                               anon  alice  bob')
        print('-' * 62)
        rows = [
            ('GET / (post list)', 'get', '/'),
            ('GET /post/<alice>/ (detail)', 'get', f'/post/{alice_post.pk}/'),
            ('GET /post/new/', 'get', '/post/new/'),
            ('GET /post/<alice>/edit/', 'get', f'/post/{alice_post.pk}/edit/'),
            ('GET /admin/', 'get', '/admin/'),
        ]
        for label, method, url in rows:
            a, _ = status(anon, method, url)
            b, _ = status(alice, method, url)
            c, _ = status(bob, method, url)
            print(f'{label:<38} {a:>4}  {b:>5}  {c:>4}')

        original = alice_post.title
        code, response = status(bob, 'post', f'/post/{alice_post.pk}/edit/', {
            'title': 'hijacked title',
            'text': 'bob tries to overwrite alice post through a crafted POST request.',
        })
        alice_post.refresh_from_db()
        print()
        print(f'Bob POST to Alice edit URL -> HTTP {code}')
        print(f'Title unchanged: {alice_post.title == original} ({alice_post.title!r})')
        print(f'403 template rendered: {"不能编辑别人的文章" in response.content.decode()}')

        code, _ = status(alice, 'post', f'/post/{alice_post.pk}/edit/', {
            'title': alice_post.title,
            'text': alice_post.text,
        })
        print(f'Alice POST to own edit URL -> HTTP {code}')

        admin_home, _ = status(root, 'get', '/admin/')
        admin_posts, _ = status(root, 'get', '/admin/blogs/blogpost/')
        print(f'Superuser GET /admin/ -> HTTP {admin_home}, /admin/blogs/blogpost/ -> HTTP {admin_posts}')

        print()
        print('Fixture posts (chronological):')
        for post in BlogPost.objects.all():
            print(f'  {post.date_added:%Y-%m-%d %H:%M}  @{post.author.username:<6} {post.title}')


if __name__ == '__main__':
    main()
