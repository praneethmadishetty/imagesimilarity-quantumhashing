from django.conf import settings
from django.conf.urls.static import static
"""
URL configuration for quantum_image_similarity project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from frontend import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('frontend.urls')), # includes urls from frontend.urls.py
    path('similarityfolder/', views.similarity_folder, name='similarity_folder'),
    path('newmanage/', views.new_manage, name='new_manage'),
    path("manage/", views.manage_images, name="manage"),
    path("detect_similarity_folder", views.detect_similarity_folder, name="detect_similarity_folder"),
    path("history", views.history, name="history"),
    path("upload_folder_images", views.upload_folder_images),
    path("newresult", views.newresult, name="newresult"),
    path("get_similarity_results", views.get_similarity_results),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
