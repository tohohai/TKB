from django.contrib import admin
from .models import *

# Tùy chỉnh tiêu đề Tiếng Việt cho đẹp
admin.site.site_header = "HỆ THỐNG QUẢN TRỊ ĐÀO TẠO"
admin.site.site_title = "Trang quản lý"
admin.site.index_title = "Danh mục dữ liệu"

# 1. CẤU HÌNH CHUNG
@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ('code', 'note')
    search_fields = ('code',)

@admin.register(TrainingLevel)
class TrainingLevelAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'form')
    search_fields = ('code', 'name') 

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'phone')
    search_fields = ('code', 'name') 

@admin.register(SpecializationGroup)
class SpecializationGroupAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')
    search_fields = ('code', 'name')

# 2. CHƯƠNG TRÌNH
@admin.register(Major)
class MajorAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'level', 'total_credits')
    search_fields = ('code', 'name')
    list_filter = ('level', 'department')
    autocomplete_fields = ['level', 'department']

@admin.register(Instructor)
class InstructorAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department', 'is_leader')
    search_fields = ('code', 'name')
    list_filter = ('department', 'is_leader')
    autocomplete_fields = ['department']

# 3. MÔN & LỚP
@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'total_periods', 'form', 'specialization_group')
    search_fields = ('code', 'name')
    list_filter = ('form', 'semester_index')
    autocomplete_fields = ['major', 'specialization_group']

@admin.register(StudentClass)
class StudentClassAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'size', 'homeroom_teacher')
    search_fields = ('code', 'name')
    autocomplete_fields = ['major', 'homeroom_teacher', 'academic_year']

# 4. PHÒNG HỌC (Có nhập liệu nhanh)
@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    search_fields = ('code', 'name')

class RoomCapabilityInline(admin.TabularInline):
    model = RoomCapability
    extra = 1
    verbose_name = "Nhóm chuyên môn hỗ trợ"
    autocomplete_fields = ['group']

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'room_type')
    search_fields = ('code', 'name')
    list_filter = ('room_type',)
    inlines = [RoomCapabilityInline]

# 5. TKB (QUAN TRỌNG)
@admin.register(TeachingAssignment)
class TeachingAssignmentAdmin(admin.ModelAdmin):
    list_display = ('section_code', 'subject', 'day_of_week', 'room_info', 'instructor', 'time_info')
    list_filter = ('academic_year', 'semester', 'day_of_week', 'room')
    search_fields = ('section_code', 'subject__name', 'instructor__name')
    autocomplete_fields = ['subject', 'room', 'instructor', 'academic_year']
    
    # Gom nhóm nhập liệu cho gọn
    fieldsets = (
        ('Thông tin chung', {'fields': ('academic_year', 'semester', 'subject', 'section_code')}),
        ('Thời gian & Địa điểm', {'fields': ('week_list', 'day_of_week', 'start_period', 'end_period', 'room')}),
        ('Giảng viên', {'fields': ('instructor', 'method')}),
    )

    def room_info(self, obj): return obj.room.code if obj.room else "-"
    room_info.short_description = "Phòng"

    def time_info(self, obj): return f"Tiết {obj.start_period}-{obj.end_period}"
    time_info.short_description = "Ca học"

# 6. CÁC BẢNG PHỤ (Đã Việt hóa và thêm tìm kiếm)

@admin.register(ResearchProject)
class ResearchProjectAdmin(admin.ModelAdmin):
    list_display = ('topic_name', 'instructor', 'year', 'workload') # Hiển thị cột
    list_filter = ('year',) # Bộ lọc bên phải
    search_fields = ('topic_name', 'instructor__name') # Tìm kiếm theo tên đề tài hoặc tên GV
    autocomplete_fields = ['instructor', 'year'] # Chọn nhanh GV

@admin.register(EnterpriseInternship)
class EnterpriseInternshipAdmin(admin.ModelAdmin):
    list_display = ('enterprise_name', 'instructor', 'year', 'workload')
    list_filter = ('year',)
    search_fields = ('enterprise_name', 'instructor__name')
    autocomplete_fields = ['instructor', 'year']


