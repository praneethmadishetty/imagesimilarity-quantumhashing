from django.urls import path
from .views import home, login_view, signup_view, home_page, logout_view, manage_images, delete_image, similarity_view, compute_similarity, history_view, upload_folder_images, newresult
from django.conf import settings
from django.conf.urls.static import static
# urls for home, login, signup
urlpatterns = [
    path('', home),
    path('login', login_view),
    path('signup', signup_view),
    path('home', home_page),
    path('logout', logout_view),
    path('manage', manage_images),
    path('delete/<int:img_id>', delete_image),
    path('similarity', similarity_view),
    path('compute', compute_similarity),
    path('history', history_view),
    path("upload_folder_images", upload_folder_images),
    path('newresult', newresult),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)