from django.db import models

# ==================================================
# 1. CẤU HÌNH HỆ THỐNG (Master Data)
# ==================================================

class AcademicYear(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã Năm học")
    note = models.TextField(blank=True, verbose_name="Ghi chú")
    
    class Meta:
        verbose_name = "Năm học"
        verbose_name_plural = "1. Quản lý Năm học"

    def __str__(self): return self.code

class TrainingLevel(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã Bậc")
    name = models.CharField(max_length=100, verbose_name="Tên Bậc (CĐ/TC)")
    form = models.CharField(max_length=50, default='Tập trung', verbose_name="Hình thức")
    
    class Meta:
        verbose_name = "Bậc đào tạo"
        verbose_name_plural = "2. Quản lý Bậc Đào tạo"

    def __str__(self): return f"{self.name} ({self.code})"

class Department(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã Khoa")
    name = models.CharField(max_length=100, verbose_name="Tên Khoa")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Điện thoại")
    
    class Meta:
        verbose_name = "Khoa / Đơn vị"
        verbose_name_plural = "3. Quản lý Khoa"

    def __str__(self): return self.name

class SpecializationGroup(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã Nhóm")
    name = models.CharField(max_length=100, verbose_name="Tên Nhóm chuyên môn")
    
    class Meta:
        verbose_name = "Nhóm Chuyên môn"
        verbose_name_plural = "4. Cấu hình Nhóm Chuyên môn (Để lọc phòng)"

    def __str__(self): return self.name

# ==================================================
# 2. CHƯƠNG TRÌNH ĐÀO TẠO
# ==================================================

class Major(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã Ngành")
    name = models.CharField(max_length=100, verbose_name="Tên Ngành")
    level = models.ForeignKey(TrainingLevel, on_delete=models.CASCADE, verbose_name="Thuộc Bậc")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name="Khoa quản lý")
    
    # Số thực theo yêu cầu của bạn
    total_credits = models.FloatField(default=0, null=True, blank=True, verbose_name="Tổng số Tín chỉ") 
    total_semesters = models.IntegerField(default=0, null=True, blank=True, verbose_name="Số Học kỳ")
    is_general = models.BooleanField(default=False, verbose_name="Là Nhóm Môn chung/Đại cương")

    class Meta:
        verbose_name = "Ngành đào tạo"
        verbose_name_plural = "5. Quản lý Ngành"

    def __str__(self): return f"{self.name} - {self.level.code}"

class Instructor(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã GV")
    name = models.CharField(max_length=100, verbose_name="Họ tên GV")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name="Thuộc Khoa")
    is_leader = models.BooleanField(default=False, verbose_name="Là Lãnh đạo")
    standard_periods = models.FloatField(default=0, verbose_name="Định mức Tiết chuẩn")

    class Meta:
        verbose_name = "Giảng viên"
        verbose_name_plural = "6. Quản lý Giảng viên"

    def __str__(self): return self.name

# ==================================================
# 3. MÔN HỌC & LỚP HỌC
# ==================================================

class Subject(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã Môn")
    name = models.CharField(max_length=200, verbose_name="Tên Môn học")
    major = models.ForeignKey(Major, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Ngành chính")
    
    specialization_group = models.ForeignKey(SpecializationGroup, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Yêu cầu Nhóm phòng")
    
    total_periods = models.FloatField(verbose_name="Tổng số Tiết/Giờ") 
    
    FORM_CHOICES = (('LT', 'Lý thuyết'), ('TH', 'Thực hành'), ('TH_LT', 'Tích hợp'))
    form = models.CharField(max_length=20, choices=FORM_CHOICES, verbose_name="Hình thức")
    semester_index = models.IntegerField(verbose_name="Học kỳ thứ")

    class Meta:
        verbose_name = "Môn học"
        verbose_name_plural = "7. Quản lý Môn học"

    def __str__(self): return f"{self.name} ({self.code})"

class StudentClass(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã Lớp")
    name = models.CharField(max_length=100, verbose_name="Tên Lớp")
    size = models.IntegerField(default=0, verbose_name="Sĩ số")
    major = models.ForeignKey(Major, on_delete=models.CASCADE, verbose_name="Ngành")
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, verbose_name="Năm nhập học")
    homeroom_teacher = models.ForeignKey(Instructor, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="GV Chủ nhiệm")
    
    class Meta:
        verbose_name = "Lớp sinh viên"
        verbose_name_plural = "8. Quản lý Lớp Sinh viên"

    def __str__(self): return self.code

# ==================================================
# 4. TÀI NGUYÊN PHÒNG HỌC
# ==================================================

class RoomType(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã Loại")
    name = models.CharField(max_length=100, verbose_name="Tên Loại phòng")
    
    class Meta:
        verbose_name = "Loại phòng"
        verbose_name_plural = "9. Cấu hình Loại phòng"
    
    def __str__(self): return self.name

class Room(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã Phòng")
    name = models.CharField(max_length=100, verbose_name="Tên Phòng")
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, verbose_name="Loại phòng")
    
    # Liên kết nhiều-nhiều
    capabilities = models.ManyToManyField(SpecializationGroup, through='RoomCapability', verbose_name="Khả năng đáp ứng")

    class Meta:
        verbose_name = "Phòng học"
        verbose_name_plural = "10. Quản lý Phòng học"

    def __str__(self): return self.code

class RoomCapability(models.Model):
    """Bảng định nghĩa mức độ ưu tiên"""
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    group = models.ForeignKey(SpecializationGroup, on_delete=models.CASCADE, verbose_name="Nhóm chuyên môn")
    
    PRIORITY_CHOICES = ((1, 'Ưu tiên 1 (Chuyên dụng)'), (2, 'Ưu tiên 2 (Đa năng)'), (3, 'Ưu tiên 3 (Dự phòng)'))
    priority = models.IntegerField(choices=PRIORITY_CHOICES, default=1, verbose_name="Mức độ ưu tiên")

    class Meta:
        unique_together = ('room', 'group')
        verbose_name = "Cấu hình chuyên môn"

# ==================================================
# 5. PHÂN CÔNG GIẢNG DẠY (TKB)
# ==================================================

class TeachingAssignment(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, verbose_name="Môn học")
    section_code = models.CharField(max_length=50, verbose_name="Mã Lớp HP")
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, verbose_name="Năm học")
    semester = models.CharField(max_length=20, verbose_name="Học kỳ")
    
    room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Phòng")
    instructor = models.ForeignKey(Instructor, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Giảng viên")
    
    day_of_week = models.IntegerField(verbose_name="Thứ")
    start_period = models.IntegerField(verbose_name="Từ tiết")
    end_period = models.IntegerField(verbose_name="Đến tiết")
    
    week_list = models.CharField(max_length=100, verbose_name="Tuần học (VD: 1,3-10)")
    method = models.CharField(max_length=50, blank=True, verbose_name="Phương thức")

    class Meta:
        verbose_name = "Lịch phân công"
        verbose_name_plural = "11. Xếp Thời Khoá Biểu"

    def __str__(self): return self.section_code

# ==================================================
# 6. CÁC BẢNG PHỤ TRỢ (NCKH & TTDN)
# ==================================================

# class ResearchProject(models.Model):
#     instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE, verbose_name="Giảng viên")
#     year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, verbose_name="Năm")
#     workload = models.FloatField(verbose_name="Giờ NCKH")
#     topic_name = models.CharField(max_length=255, verbose_name="Tên đề tài")

#     class Meta:
#         verbose_name = "Nghiên cứu khoa học"
#         verbose_name_plural = "12. Quản lý NCKH"

# class EnterpriseInternship(models.Model):
#     instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE, verbose_name="Giảng viên")
#     year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, verbose_name="Năm")
#     workload = models.FloatField(verbose_name="Giờ TTDN")
#     enterprise_name = models.CharField(max_length=255, verbose_name="Tên Doanh nghiệp")

#     class Meta:
#         verbose_name = "Thực tập Doanh nghiệp"
#         verbose_name_plural = "13. Quản lý TTDN"

# ==================================================
# CẬP NHẬT GIẢNG VIÊN & ĐỊNH MỨC KÉP
# ==================================================

class Instructor(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Mã GV")
    name = models.CharField(max_length=100, verbose_name="Họ tên")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name="Khoa")
    is_leader = models.BooleanField(default=False, verbose_name="Lãnh đạo")
    
    # [CẬP NHẬT MỚI] Cấu hình 2 loại định mức
    teaching_quota = models.FloatField(default=415, verbose_name="Định mức GIẢNG DẠY (Tiết)")
    admin_quota = models.FloatField(default=480, verbose_name="Định mức HÀNH CHÍNH (Giờ)")
    
    # Hệ số quy đổi: 3.2 giờ HC = 1 tiết dạy
    conversion_ratio = models.FloatField(default=3.2, verbose_name="Hệ số quy đổi (HC sang Tiết)")

    competencies = models.ManyToManyField(Subject, through='InstructorCompetency', verbose_name="Năng lực")

    class Meta:
        verbose_name = "Giảng viên"
        verbose_name_plural = "6. Quản lý Giảng viên"

    def __str__(self): return self.name

    # --- HÀM TÍNH TOÁN CÔNG SUẤT (LOGIC CỐT LÕI) ---
    def get_performance_report(self, year_obj):
        """
        Trả về báo cáo chi tiết tình hình thực hiện định mức của GV trong năm
        """
        # 1. Tính tổng Giờ hành chính đã làm (NCKH + TTDN + Bồi dưỡng)
        nckh_hours = sum(p.hours for p in self.researchproject_set.filter(year=year_obj))
        ttdn_hours = sum(i.hours for i in self.enterpriseinternship_set.filter(year=year_obj))
        study_hours = sum(s.hours for s in self.professionaldevelopment_set.filter(year=year_obj))
        
        total_admin_hours_done = nckh_hours + ttdn_hours + study_hours
        
        # 2. Quy đổi Giờ hành chính sang Tiết chuẩn
        # Công thức: Số giờ / 3.2
        converted_periods = round(total_admin_hours_done / self.conversion_ratio, 2)
        
        # 3. Tính % hoàn thành Hành chính
        admin_completion_rate = round((total_admin_hours_done / self.admin_quota) * 100, 1) if self.admin_quota else 0

        return {
            'nckh': nckh_hours,
            'ttdn': ttdn_hours,
            'study': study_hours,
            'total_admin_hours': total_admin_hours_done,
            'converted_to_periods': converted_periods, # Số tiết quy đổi được cộng thêm
            'admin_completion_rate': admin_completion_rate
        }

# ... (Giữ nguyên InstructorCompetency, Subject, StudentClass, Room...) ...

# ==================================================
# CẬP NHẬT CÁC HOẠT ĐỘNG HÀNH CHÍNH (ADMIN ACTIVITIES)
# ==================================================

class ResearchProject(models.Model):
    instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE, verbose_name="Giảng viên")
    year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, verbose_name="Năm học")
    hours = models.FloatField(default=0, verbose_name="Số giờ thực hiện") # Đổi tên field cho thống nhất
    topic_name = models.CharField(max_length=255, verbose_name="Tên đề tài")
    
    class Meta:
        verbose_name = "Hoạt động NCKH"
        verbose_name_plural = "12. Quản lý NCKH (Hành chính)"

class EnterpriseInternship(models.Model):
    instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE, verbose_name="Giảng viên")
    year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, verbose_name="Năm học")
    hours = models.FloatField(default=0, verbose_name="Số giờ thực hiện")
    enterprise_name = models.CharField(max_length=255, verbose_name="Đơn vị thực tập")

    class Meta:
        verbose_name = "Hoạt động TTDN"
        verbose_name_plural = "13. Quản lý TTDN (Hành chính)"

class ProfessionalDevelopment(models.Model):
    """[MỚI] Bảng Học tập bồi dưỡng"""
    instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE, verbose_name="Giảng viên")
    year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, verbose_name="Năm học")
    hours = models.FloatField(default=0, verbose_name="Số giờ thực hiện")
    content = models.CharField(max_length=255, verbose_name="Nội dung bồi dưỡng")
    
    class Meta:
        verbose_name = "Học tập Bồi dưỡng"
        verbose_name_plural = "14. Quản lý Bồi dưỡng (Hành chính)"