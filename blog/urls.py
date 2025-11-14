from . import views
from django.urls import path

urlpatterns = [
    path('', views.home,name='home_page'),
    path('register/', views.register_view,name='register'),
    path('main/', views.main_view,name='main'),
    path('create/', views.create,name='create_post'),
    path('like/<int:post_id>/', views.toggle_like, name='toggle_like'),
    path('logout/', views.logout_fun, name='logout'),
    path('edit/<int:post_id>/', views.edit_post, name='edit'),
    path('delete/<int:post_id>/', views.delete_post, name='delete_post'),

]
