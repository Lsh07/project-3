from django.conf import settings
from django.db import models
from django.urls import reverse


class BlogPost(models.Model):
    """A single blog post written by a registered user."""

    title = models.CharField('标题', max_length=200)
    text = models.TextField('正文')
    date_added = models.DateTimeField('发布时间', auto_now_add=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blog_posts',
        verbose_name='作者',
    )

    class Meta:
        # Chronological order: the oldest post is shown first.
        ordering = ['date_added']
        verbose_name = '博客文章'
        verbose_name_plural = '博客文章'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blogs:post_detail', args=[self.pk])

    @property
    def excerpt(self):
        """Short plain-text preview used on the home page."""
        return self.text[:160] + ('…' if len(self.text) > 160 else '')
