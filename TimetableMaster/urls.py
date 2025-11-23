from django.contrib import admin
from django.urls import path
from scheduling import views # Import views từ app scheduling

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Đường dẫn trang Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Đường dẫn để xử lý cập nhật (khi bấm nút Lưu)
    path('update-schedule/<int:assignment_id>/', views.update_schedule, name='update_schedule'),
    path('auto-generate/', views.auto_generate_classes, name='auto_generate'),
]