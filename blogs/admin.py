from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'date_added')
    list_filter = ('author', 'date_added')
    search_fields = ('title', 'text')
    readonly_fields = ('date_added',)
    date_hierarchy = 'date_added'
    ordering = ('-date_added',)
