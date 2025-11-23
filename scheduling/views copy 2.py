from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import TeachingAssignment, AcademicYear, Subject, Room, Instructor

def scheduling_dashboard(request):
    """
    Trang chính để xếp thời khóa biểu
    """
    # 1. Lấy năm học mặc định (Ví dụ lấy cái đầu tiên hoặc cái mới nhất)
    # Trong thực tế bạn có thể làm dropdown để chọn năm học
    current_year = AcademicYear.objects.first()
    
    if not current_year:
        return render(request, 'scheduling/dashboard.html', {'error': 'Chưa có dữ liệu Năm học!'})

    # 2. Lấy danh sách các lớp HP (Phân công) trong năm đó
    # Sắp xếp: Những lớp chưa xếp phòng lên trước (để dễ nhìn)
    assignments = TeachingAssignment.objects.filter(academic_year=current_year).order_by('room', 'subject__name')

    # 3. Lấy dữ liệu phụ trợ để nạp vào dropdown (khi sửa nhanh)
    rooms = Room.objects.all()
    instructors = Instructor.objects.all()

    context = {
        'year': current_year,
        'assignments': assignments,
        'rooms': rooms,
        'instructors': instructors,
    }
    return render(request, 'scheduling/dashboard.html', context)

def update_schedule(request, assignment_id):
    """
    Hàm xử lý khi người dùng bấm lưu chỉnh sửa lịch nhanh
    """
    if request.method == 'POST':
        assignment = get_object_or_404(TeachingAssignment, id=assignment_id)
        
        # Lấy dữ liệu từ form
        room_id = request.POST.get('room')
        day = request.POST.get('day')
        start = request.POST.get('start')
        end = request.POST.get('end')
        instructor_id = request.POST.get('instructor')
        
        # Cập nhật vào Database
        if room_id: assignment.room_id = room_id
        if day: assignment.day_of_week = int(day)
        if start: assignment.start_period = int(start)
        if end: assignment.end_period = int(end)
        if instructor_id: assignment.instructor_id = instructor_id
        
        assignment.save()
        messages.success(request, f"Đã cập nhật lịch cho lớp {assignment.section_code}")
        
    return redirect('dashboard')