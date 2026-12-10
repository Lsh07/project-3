from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def home(request):
    """Public home page listing every post in chronological order."""
    posts = BlogPost.objects.select_related('author').all()
    return render(request, 'blogs/home.html', {'posts': posts})


def post_detail(request, pk):
    """Public detail page for one post."""
    post = get_object_or_404(BlogPost.objects.select_related('author'), pk=pk)
    return render(request, 'blogs/post_detail.html', {'post': post})


@login_required
def new_post(request):
    """Create a post; the current user is stored as its author."""
    if request.method == 'POST':
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, '文章已发布。')
            return redirect(post)
    else:
        form = BlogPostForm()
    return render(request, 'blogs/post_form.html', {
        'form': form,
        'page_title': '写新文章',
        'submit_label': '发布',
    })


@login_required
def edit_post(request, pk):
    """Edit an existing post, but only if the current user owns it."""
    post = get_object_or_404(BlogPost, pk=pk)

    # Ownership check happens before the form is bound or validated.
    if post.author_id != request.user.id:
        raise PermissionDenied('你只能编辑自己发布的文章。')

    if request.method == 'POST':
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, '文章已更新。')
            return redirect(post)
    else:
        form = BlogPostForm(instance=post)

    return render(request, 'blogs/post_form.html', {
        'form': form,
        'post': post,
        'page_title': '编辑文章',
        'submit_label': '保存修改',
    })
