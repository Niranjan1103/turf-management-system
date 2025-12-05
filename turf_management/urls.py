from django.contrib import admin
from django.urls import path
from app import views
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Home Page
    path('', views.index, name='index'),

    # Authentication
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Turf Pages
    path('turfs/', views.turf_list, name='turf_list'),
    path('register-turf/', views.turfreg, name='turfreg'),  
    path('book/<int:id>/', views.book_turf, name='book_turf'),
    path('', include('app.urls')),   # use your app name
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


    


