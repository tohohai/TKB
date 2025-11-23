from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from .models import TeachingAssignment, AcademicYear, Room, Instructor
from .utils import generate_assignments_for_semester # Import hàm vừa viết
from .models import Subject, StudentClass, TeachingAssignment, AcademicYear
def dashboard(request):
    # 1. Lấy các tham số lọc từ URL (nếu có)
    selected_year_id = request.GET.get('year')
    selected_semester = request.GET.get('semester')

    # 2. Lấy danh sách để nạp vào Dropdown lọc
    years = AcademicYear.objects.all()
    # Lấy danh sách các học kỳ duy nhất đã có trong phân công (Vd: HK1, HK2)
    semesters = TeachingAssignment.objects.values_list('semester', flat=True).distinct()

    # 3. Logic Lọc dữ liệu
    assignments = TeachingAssignment.objects.all()

    # Nếu người dùng chọn Năm -> Lọc theo năm
    if selected_year_id:
        assignments = assignments.filter(academic_year_id=selected_year_id)
    else:
        # Mặc định lấy năm mới nhất
        latest_year = AcademicYear.objects.last()
        if latest_year:
            assignments = assignments.filter(academic_year=latest_year)
            selected_year_id = latest_year.id

    # Nếu người dùng chọn Học kỳ -> Lọc tiếp theo học kỳ
    if selected_semester:
        assignments = assignments.filter(semester=selected_semester)

    # Sắp xếp: Ưu tiên môn chưa xếp lên đầu, sau đó theo tên môn
    assignments = assignments.order_by('room', 'subject__name')

    # 4. Thống kê nhanh cho các thẻ Dashboard
    total_count = assignments.count()
    scheduled_count = assignments.filter(room__isnull=False).count()
    unscheduled_count = total_count - scheduled_count

    # 5. Dữ liệu phụ trợ cho form sửa
    rooms = Room.objects.all()
    instructors = Instructor.objects.all()

    context = {
        'assignments': assignments,
        'years': years,
        'semesters': semesters,
        'selected_year_id': int(selected_year_id) if selected_year_id else None,
        'selected_semester': selected_semester,
        
        'total_count': total_count,
        'scheduled_count': scheduled_count,
        'unscheduled_count': unscheduled_count,
        
        'rooms': rooms,
        'instructors': instructors,
    }
    return render(request, 'scheduling/dashboard.html', context)

# Hàm update_schedule giữ nguyên như cũ
def update_schedule(request, assignment_id):
    if request.method == 'POST':
        assignment = get_object_or_404(TeachingAssignment, id=assignment_id)
        room_id = request.POST.get('room')
        day = request.POST.get('day')
        start = request.POST.get('start')
        end = request.POST.get('end')
        instructor_id = request.POST.get('instructor')
        
        if room_id: assignment.room_id = room_id
        if day: assignment.day_of_week = int(day)
        if start: assignment.start_period = int(start)
        if end: assignment.end_period = int(end)
        if instructor_id: assignment.instructor_id = instructor_id
        
        assignment.save()
        messages.success(request, f"Đã lưu: {assignment.section_code}")
        
    # Quay lại trang dashboard nhưng giữ nguyên các tham số lọc
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

def auto_generate_classes(request):
    if request.method == 'POST':
        year = request.POST.get('year_code') # VD: 2025-2026
        semester = request.POST.get('semester_type') # VD: HK1
        
        if not year or not semester:
            messages.error(request, "Vui lòng chọn Năm và Học kỳ!")
            return redirect('dashboard')

        # Gọi hàm xử lý logic
        count, msg = generate_assignments_for_semester(year, semester)
        
        if count > 0:
            messages.success(request, msg)
        else:
            messages.warning(request, msg)
            
    return redirect('dashboard')



def generate_assignments_for_semester(year_code, semester_input):
    """
    Hàm tự động sinh lớp theo quy luật Kỳ Chẵn/Lẻ và Khoá học
    """
    # 1. Xác định các kỳ cần mở
    if semester_input == 'HK1':
        target_indices = [1, 3, 5] # Kỳ lẻ
    else:
        target_indices = [2, 4, 6] # Kỳ chẵn

    # 2. Lấy năm học hiện tại
    try:
        academic_year = AcademicYear.objects.get(code=year_code)
    except AcademicYear.DoesNotExist:
        return 0, f"Không tìm thấy năm học mã '{year_code}'! Vui lòng kiểm tra lại danh mục Năm học."

    count_created = 0
    
    # 3. Quét tất cả các Lớp sinh viên
    all_classes = StudentClass.objects.all()

    for student_class in all_classes:
        # --- LOGIC TÍNH NĂM THỨ MẤY ---
        # Lấy năm nhập học từ mã lớp hoặc quan hệ
        if not student_class.academic_year:
            continue # Bỏ qua nếu lớp chưa gán năm nhập học

        start_year_str = student_class.academic_year.code[:4] # Vd: "2024"
        current_year_str = year_code[:4] # Vd: "2025"
        
        try:
            year_diff = int(current_year_str) - int(start_year_str) + 1 # Năm thứ mấy
        except:
            continue 

        # Tính kỳ hiện tại (Công thức tương đối)
        semester_base = 1 if semester_input == 'HK1' else 2
        current_semester_index = (year_diff - 1) * 2 + semester_base

        if current_semester_index not in target_indices:
            continue 

        # 4. Tìm môn học tương ứng
        subjects_to_learn = Subject.objects.filter(
            major=student_class.major,
            semester_index=current_semester_index
        )
        
        # 5. Tạo Phân công giảng dạy
        for subject in subjects_to_learn:
            section_code = f"{subject.code}_{student_class.code}"
            
            # Kiểm tra trùng
            exists = TeachingAssignment.objects.filter(
                section_code=section_code,
                academic_year=academic_year,
                semester=semester_input
            ).exists()
            
            if not exists:
                # Tính toán số tiết mặc định mỗi buổi
                # Nếu là Lý thuyết (LT) -> thường học 5 tiết
                # Nếu là Thực hành (TH) -> thường học 4 tiết
                periods_per_session = 4 if subject.form == 'TH' else 5
                
                TeachingAssignment.objects.create(
                    subject=subject,
                    section_code=section_code,
                    academic_year=academic_year,
                    semester=semester_input,
                    
                    # Mặc định xếp vào Thứ 2, Tiết 1 để chờ xếp lại
                    day_of_week=2, 
                    start_period=1,
                    end_period=1 + periods_per_session - 1, # Vd: 1 đến 5
                    
                    week_list="1-15", # Mặc định học 15 tuần
                    # ĐÃ XÓA DÒNG total_weeks=15 ĐỂ SỬA LỖI TYPE ERROR
                )
                count_created += 1

    return count_created, f"Đã sinh thành công {count_created} lớp học phần mới!"