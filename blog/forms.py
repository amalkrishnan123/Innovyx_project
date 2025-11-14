from django.forms import ModelForm
from . models import Post
from django.contrib.auth.models import User
class BlogForm(ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'tags']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super(BlogForm, self).__init__(*args, **kwargs)

        # Filter tags: show only non-superuser users, excluding the current user
        if user:
            self.fields['tags'].queryset = User.objects.filter(is_superuser=False).exclude(id=user.id)
        else:
            self.fields['tags'].queryset = User.objects.filter(is_superuser=False)

        # Optional placeholder text
        self.fields['tags'].label = 'Tag People'
        self.fields['tags'].widget.attrs.update({'placeholder': 'Tag people'})      

from .models import Comment

class CommentForm(ModelForm):
    class Meta:
        model = Comment
        fields = ['content']        