from .models import Subject, StudentClass, TeachingAssignment, AcademicYear

def generate_assignments_for_semester(year_code, semester_input):
    """
    Hàm tự động sinh lớp theo quy luật Kỳ Chẵn/Lẻ và Khoá học
    year_code: Ví dụ "2025-2026"
    semester_input: "HK1" hoặc "HK2"
    """
    # 1. Xác định các kỳ cần mở (Target Semesters)
    if semester_input == 'HK1':
        target_indices = [1, 3, 5] # Kỳ lẻ
    else:
        target_indices = [2, 4, 6] # Kỳ chẵn

    # 2. Lấy năm học hiện tại
    try:
        academic_year = AcademicYear.objects.get(code=year_code)
    except AcademicYear.DoesNotExist:
        return 0, "Không tìm thấy năm học này!"

    count_created = 0
    
    # 3. Quét tất cả các Lớp sinh viên đang hoạt động
    # (Trong thực tế có thể lọc thêm status='Active' nếu có)
    all_classes = StudentClass.objects.all()

    for student_class in all_classes:
        # Tính toán xem lớp này đang ở năm thứ mấy?
        # Giả sử lớp CD24 nhập học 2024. Năm hiện tại là 2025.
        # -> Đang là năm 2 -> Cần học kỳ 3 hoặc 4.
        
        # Lấy năm nhập học từ mã lớp hoặc quan hệ (VD: CD24 -> 2024)
        # Ở đây ta dùng cột academic_year trong bảng StudentClass
        start_year_str = student_class.academic_year.code[:4] # Lấy 4 số đầu "2024"
        current_year_str = year_code[:4] # Lấy 4 số đầu "2025"
        
        try:
            year_diff = int(current_year_str) - int(start_year_str) + 1 # Năm thứ mấy
        except:
            continue # Bỏ qua nếu lỗi parse năm

        # Tính kỳ hiện tại của lớp đó
        # Nếu năm 1: Kỳ 1 (HK1) hoặc 2 (HK2)
        # Nếu năm 2: Kỳ 3 (HK1) hoặc 4 (HK2)
        # Công thức: (Năm thứ N - 1) * 2 + (1 nếu HK1, 2 nếu HK2)
        semester_base = 1 if semester_input == 'HK1' else 2
        current_semester_index = (year_diff - 1) * 2 + semester_base

        # Kiểm tra xem kỳ này có nằm trong list cần mở không
        if current_semester_index not in target_indices:
            continue 

        # 4. Tìm môn học tương ứng với kỳ này và ngành này
        subjects_to_learn = Subject.objects.filter(
            major=student_class.major,
            semester_index=current_semester_index
        )
        
        # 5. Tạo Phân công giảng dạy
        for subject in subjects_to_learn:
            # Tạo mã lớp HP tự động: TênMôn_TênLớp
            section_code = f"{subject.code}_{student_class.code}"
            
            # Kiểm tra xem đã tạo chưa để tránh trùng
            exists = TeachingAssignment.objects.filter(
                section_code=section_code,
                academic_year=academic_year,
                semester=semester_input
            ).exists()
            
            if not exists:
                TeachingAssignment.objects.create(
                    subject=subject,
                    section_code=section_code,
                    academic_year=academic_year,
                    semester=semester_input,
                    day_of_week=2, # Mặc định, chờ xếp
                    start_period=1,
                    end_period=subject.total_periods, # Tạm lấy tổng
                    week_list="Chờ xếp",
                    total_weeks=15
                )
                count_created += 1

    return count_created, f"Đã sinh thành công {count_created} lớp học phần mới!"