from django.contrib.auth.models import User
from django.shortcuts import render,redirect
from django.contrib.auth import authenticate,login,logout
from . models import Post,Comment,Like
from . forms import BlogForm,CommentForm
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q

# Create your views here.
def home(request):
     error_message=None
     if request.POST:
          username=request.POST['username']
          password=request.POST['password']
          user=authenticate(username=username,password=password)
          if user:
               login(request,user)
               return redirect('main')
          else:
               error_message='invalid credentials'
     return render(request,'home_page.html',{'error_message':error_message})

def register_view(request):
    user=None
    error_message=None
    if request.POST:
        username=request.POST['username']
        password=request.POST['password']
        try:
            user=User.objects.create_user(username=username,password=password)
            return redirect('home_page')
        except Exception as e:
               error_message=str(e)         
    return render(request,'register.html',{'user':user,'error_message':error_message})
@login_required(login_url='/home_page/')
def main_view(request):
    blog_details = Post.objects.all()
    frm = CommentForm()

    # SEARCH
    search_query = request.GET.get('search', '')
    if search_query:
        blog_details = blog_details.filter(
            Q(title__icontains=search_query) | Q(content__icontains=search_query)
        )

    # FILTER BY AUTHOR 
    author_filter = request.GET.get('author', '')
    if author_filter:
        blog_details = blog_details.filter(author__username=author_filter)

    # SORT 
    sort_by = request.GET.get('sort', '')
    if sort_by == 'latest':
        blog_details = blog_details.order_by('-created_at')
    elif sort_by == 'oldest':
        blog_details = blog_details.order_by('created_at')
    elif sort_by == 'most_liked':
        blog_details = blog_details.annotate(num_likes=Count('likes')).order_by('-num_likes')

    #  USER LIKES
    user_likes = []
    if request.user.is_authenticated:
        user_likes = Like.objects.filter(user=request.user).values_list('post_id', flat=True)

    if request.method == "POST":
        frm = CommentForm(request.POST)
        blog_id = request.POST.get('blog_id')
        blog = get_object_or_404(Post, id=blog_id)
        parent_id = request.POST.get('parent_id')

        if frm.is_valid():
            comment = frm.save(commit=False)
            comment.post = blog
            comment.user = request.user
            if parent_id:
                parent_comment = Comment.objects.get(id=parent_id)
                comment.parent = parent_comment
            comment.save()
            return redirect('main')
    authors = Post.objects.values_list('author__username', flat=True).distinct()

    return render(request, 'main_page.html', {
        'blog': blog_details,
        'frm': frm,
        'user_likes': user_likes,
        'search_query': search_query,
        'author_filter': author_filter,
        'sort_by': sort_by,
        'authors': authors,
    })

@login_required(login_url='/home_page/')
def create(request):
    if request.method == 'POST':
        form = BlogForm(request.POST, user=request.user)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            form.save_m2m()
            return redirect('main')
    else:
        form = BlogForm(user=request.user)

    return render(request, 'create_post.html', {'frm': form})


@login_required(login_url='/home_page/')
def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like_obj, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like_obj.delete()
    return redirect('main') 

@login_required(login_url='/home_page/')
def logout_fun(request):
     logout(request)
     return redirect('home_page')

@login_required(login_url='/home_page/')
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user)

    if request.method == "POST":
        form = BlogForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('main')
    else:
        form = BlogForm(instance=post)

    return render(request, 'edit_post.html', {'frm': form, 'post': post})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user)
    post.delete()
    return redirect('main')

    