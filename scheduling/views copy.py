from django.shortcuts import render
# CHỈ IMPORT NHỮNG MODEL ĐANG CÓ THỰC SỰ
from .models import TeachingAssignment, AcademicYear

def dashboard(request):
    # Lấy năm học mặc định (Cần nhập liệu AcademicYear trước thì mới có dữ liệu)
    current_year = AcademicYear.objects.first()
    
    # Lấy danh sách các phân công giảng dạy
    assignments = TeachingAssignment.objects.all()
    
    # Thống kê nhanh
    total_classes = assignments.count()
    scheduled_classes = assignments.exclude(room__isnull=True).count() # Đã có phòng
    unscheduled_classes = total_classes - scheduled_classes # Chưa có phòng

    context = {
        'year': current_year,
        'assignments': assignments,
        'total': total_classes,
        'scheduled': scheduled_classes,
        'unscheduled': unscheduled_classes,
    }
    return render(request, 'dashboard.html', context)