from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Shared form for creating and editing a blog post."""

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'input',
                'placeholder': '给文章起一个标题',
                'maxlength': 200,
            }),
            'text': forms.Textarea(attrs={
                'class': 'input textarea',
                'rows': 12,
                'placeholder': '写下你的想法……',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].error_messages['required'] = '标题不能为空。'
        self.fields['text'].error_messages['required'] = '正文不能为空。'

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('标题不能为空。')
        return title

    def clean_text(self):
        text = self.cleaned_data['text'].strip()
        if len(text) < 10:
            raise forms.ValidationError('正文至少需要 10 个字符。')
        return text
