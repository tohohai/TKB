from django.contrib import admin
from django.urls import path
from scheduling.views import dashboard # Import cái view vừa viết

urlpatterns = [
    path('admin/', admin.site.urls),
    path('dashboard/', dashboard, name='dashboard'), # Đường dẫn mới
    path('', dashboard), # Mặc định vào trang chủ là dashboard luôn
]