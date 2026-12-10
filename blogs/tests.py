from datetime import datetime, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost

User = get_user_model()


class BlogTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user('alice', password='AliceDemo2026!')
        cls.bob = User.objects.create_user('bob', password='BobDemo2026!')

    def make_post(self, author, title, text, minutes_ago=0):
        post = BlogPost.objects.create(author=author, title=title, text=text)
        # auto_now_add ignores explicit values, so overwrite it afterwards.
        BlogPost.objects.filter(pk=post.pk).update(
            date_added=timezone.now() - timedelta(minutes=minutes_ago)
        )
        post.refresh_from_db()
        return post


class PublicAccessTests(BlogTestBase):
    def test_home_page_is_public_and_lists_posts_in_chronological_order(self):
        older = self.make_post(self.alice, '第一篇', '这是最早发布的一篇文章，内容足够长。', minutes_ago=10)
        newer = self.make_post(self.bob, '第二篇', '这是稍后发布的一篇文章，内容也足够长。', minutes_ago=1)

        response = self.client.get(reverse('blogs:home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '第一篇')
        self.assertContains(response, '第二篇')
        posts = list(response.context['posts'])
        self.assertEqual(posts, [older, newer])

    def test_post_detail_is_public(self):
        post = self.make_post(self.alice, '公开文章', '任何人都可以阅读这篇文章的正文内容。')

        response = self.client.get(post.get_absolute_url())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '公开文章')
        self.assertContains(response, '任何人都可以阅读')


class AuthenticationTests(BlogTestBase):
    def test_new_post_requires_login(self):
        response = self.client.get(reverse('blogs:new_post'))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('blogs:new_post')}",
        )
        self.assertEqual(BlogPost.objects.count(), 0)

    def test_anonymous_cannot_edit_a_post(self):
        post = self.make_post(self.alice, '原文', '这是原始正文，稍后尝试被匿名用户修改。')

        response = self.client.get(reverse('blogs:edit_post', args=[post.pk]))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_logged_in_user_can_create_post_and_becomes_author(self):
        self.client.force_login(self.bob)

        response = self.client.post(reverse('blogs:new_post'), {
            'title': '我的新文章',
            'text': '这是登录用户发布的一篇新文章，正文长度足够。',
        })

        post = BlogPost.objects.get(title='我的新文章')
        self.assertRedirects(response, post.get_absolute_url())
        self.assertEqual(post.author, self.bob)


class OwnershipTests(BlogTestBase):
    def test_owner_can_edit_own_post(self):
        post = self.make_post(self.alice, '可编辑', '这是作者自己的文章，应该可以正常编辑。')
        self.client.force_login(self.alice)

        response = self.client.post(reverse('blogs:edit_post', args=[post.pk]), {
            'title': '已经修改的标题',
            'text': '这是修改之后的正文，长度依然满足要求。',
        })

        post.refresh_from_db()
        self.assertRedirects(response, post.get_absolute_url())
        self.assertEqual(post.title, '已经修改的标题')
        self.assertEqual(post.text, '这是修改之后的正文，长度依然满足要求。')

    def test_user_cannot_edit_others_post(self):
        post = self.make_post(self.alice, '爱丽丝的文章', '这篇文章属于 Alice，Bob 不应该能修改。')
        self.client.force_login(self.bob)

        response = self.client.post(reverse('blogs:edit_post', args=[post.pk]), {
            'title': '被篡改的标题',
            'text': 'Bob 试图通过 POST 请求修改 Alice 的文章内容。',
        })

        post.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(post.title, '爱丽丝的文章')
        self.assertContains(response, '只能编辑自己', status_code=403)


class FormValidationTests(BlogTestBase):
    def test_blank_title_is_rejected(self):
        self.client.force_login(self.alice)

        response = self.client.post(reverse('blogs:new_post'), {
            'title': '   ',
            'text': '正文内容长度足够，但标题是空白的。',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'title', '标题不能为空。')
        self.assertEqual(BlogPost.objects.count(), 0)

    def test_too_short_text_is_rejected(self):
        self.client.force_login(self.alice)

        response = self.client.post(reverse('blogs:new_post'), {
            'title': '短正文',
            'text': '太短',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'text', '正文至少需要 10 个字符。')
        self.assertEqual(BlogPost.objects.count(), 0)

    def test_edit_form_is_prefilled(self):
        post = self.make_post(self.alice, '预填标题', '这是用于检查编辑表单预填效果的正文。')
        self.client.force_login(self.alice)

        response = self.client.get(reverse('blogs:edit_post', args=[post.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '预填标题')
        self.assertContains(response, '这是用于检查编辑表单预填效果的正文。')


class ModelTests(BlogTestBase):
    def test_str_and_absolute_url(self):
        post = self.make_post(self.alice, '模型测试', '用于测试模型字符串表示与绝对地址。')

        self.assertEqual(str(post), '模型测试')
        self.assertEqual(post.get_absolute_url(), f'/post/{post.pk}/')

    def test_excerpt_is_truncated(self):
        post = BlogPost.objects.create(
            author=self.alice,
            title='长文',
            text='字' * 300,
        )

        self.assertEqual(len(post.excerpt), 161)
        self.assertTrue(post.excerpt.endswith('…'))
