from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('folder/<int:folder_id>/', views.folder_view, name='folder_view'),
    path('upload/', views.upload_document, name='upload_document'),
    path('create_folder/', views.create_folder, name='create_folder'),
    path('toggle_document_star/', views.toggle_document_star, name='toggle_document_star'),
    path('toggle_folder_star/', views.toggle_folder_star, name='toggle_folder_star'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
]
