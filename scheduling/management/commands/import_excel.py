import pandas as pd
from django.core.management.base import BaseCommand
from django.db import transaction
from scheduling.models import *
import re

class Command(BaseCommand):
    help = 'Import dữ liệu Thời khoá biểu từ file Excel'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Đường dẫn đến file Excel')
        parser.add_argument('--semester', type=str, default='HK1_2425', help='Mã học kỳ (Vd: HK1_2425)')

    def handle(self, *args, **options):
        file_path = options['file_path']
        semester_code = options['semester']

        self.stdout.write(f"Đang đọc file: {file_path}...")
        
        # Đọc file Excel bằng Pandas
        try:
            df = pd.read_excel(file_path)
            # Chuẩn hoá tên cột (Viết thường, bỏ dấu cách thừa)
            df.columns = [c.strip().lower() for c in df.columns]
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Lỗi đọc file: {e}"))
            return

        # Đảm bảo Học kỳ tồn tại
        term, _ = Semester.objects.get_or_create(
            code=semester_code,
            defaults={
                'name': 'Học kỳ Mới (Auto)', 
                'start_date': '2024-09-05', 
                'weeks_count': 18,
                'parity': 'ODD'
            }
        )

        count_created = 0
        
        # Dùng transaction để đảm bảo an toàn dữ liệu (lỗi là rollback hết)
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    self.process_row(row, term)
                    count_created += 1
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f"Lỗi dòng {index+2}: {e}"))

        self.stdout.write(self.style.SUCCESS(f"Xong! Đã xử lý thành công {count_created} dòng."))

    def process_row(self, row, term):
        # --- 1. MAPPING CỘT EXCEL (Bạn sửa tên cột ở đây cho khớp file thật) ---
        # Giả sử file Excel bạn có các cột: Mã MH, Tên MH, Số TC, Mã Lớp, Khoa...
        ma_mh = str(row.get('mã môn học', '')).strip()
        ten_mh = str(row.get('tên môn học', '')).strip()
        tin_chi = str(row.get('số tín chỉ', '0')).strip() # Vd: 3(1,2)
        ma_lop = str(row.get('mã lớp môn học', '')).strip() # Vd: MH12301
        lop_hanh_chinh = str(row.get('lớp', '')).strip() # Vd: 23CDTH01
        ten_khoa = str(row.get('khoa', 'Khoa Chung')).strip()

        if not ma_mh or ma_mh == 'nan': return # Bỏ qua dòng trống

        # --- 2. XỬ LÝ KHOA (DEPARTMENT) ---
        dept_code = ten_khoa.upper().replace(' ', '_')[:10]
        dept, _ = Department.objects.get_or_create(
            code=dept_code,
            defaults={'name': ten_khoa, 'is_internal': 'CNTT' in ten_khoa.upper()} 
            # Logic: Nếu tên khoa có chữ CNTT thì coi là khoa mình
        )

        # --- 3. XỬ LÝ MÔN HỌC (COURSE) - LOGIC QUAN TRỌNG ---
        # Phân loại MH vs MĐ
        unit_type = 'PERIOD'
        std_load = 5.0
        room_type = 'THEORY'
        
        if ma_mh.startswith('MĐ'):
            unit_type = 'HOUR'
            std_load = 4.0 # 4 giờ/buổi
            room_type = 'PRACTICE'
        elif ma_mh.startswith('MH'):
            unit_type = 'PERIOD'
            std_load = 5.0 # 5 tiết/buổi
            room_type = 'THEORY' # Mặc định Lý thuyết, sau này sửa tay nếu cần

        # Xử lý tổng khối lượng (Total Volume) từ cột Tín chỉ
        # Nếu là "3(1,2)" -> Lấy tổng là 3? Hay lấy chi tiết?
        # Ở đây tạm thời mình lấy số đầu tiên làm tổng khối lượng quy đổi
        # Bạn có thể tùy chỉnh logic này
        total_vol = 45 # Mặc định
        match = re.search(r'\d+', tin_chi)
        if match:
            val = int(match.group())
            if unit_type == 'PERIOD':
                total_vol = val * 15 # 1 TC = 15 tiết
            else:
                total_vol = val * 15 # Quy đổi giờ cũng tương tự tuỳ quy chế
        
        course, created = Course.objects.update_or_create(
            code=ma_mh,
            defaults={
                'name': ten_mh,
                'department': dept,
                'unit_type': unit_type,
                'total_volume': total_vol,
                'standard_load_per_session': std_load,
                'default_room_type': room_type,
                'credit_string': tin_chi
            }
        )

        # --- 4. XỬ LÝ LỚP HÀNH CHÍNH (STUDENT GROUP) ---
        # Tạo tạm hệ thống và chuyên ngành mặc định nếu chưa có
        sys_code = 'CD' if 'CD' in lop_hanh_chinh else 'TC'
        system, _ = TrainingSystem.objects.get_or_create(code=sys_code, defaults={'name': sys_code})
        
        spec, _ = Specialization.objects.get_or_create(
            code=f"GEN_{sys_code}", 
            defaults={'name': 'Chung', 'training_system': system, 'department': dept}
        )
        
        cohort_code = lop_hanh_chinh[:4] if len(lop_hanh_chinh) > 4 else 'K24'
        cohort, _ = Cohort.objects.get_or_create(code=cohort_code, defaults={'year': 2024})

        group, _ = StudentGroup.objects.get_or_create(
            name=lop_hanh_chinh,
            defaults={
                'cohort': cohort,
                'specialization': spec,
                'size': 40
            }
        )

        # --- 5. TẠO LỚP HỌC PHẦN (CLASS SECTION) ---
        section, sec_created = ClassSection.objects.get_or_create(
            section_code=ma_lop,
            semester=term,
            defaults={
                'course': course,
                'enrollment': group.size
            }
        )
        # Liên kết lớp sinh viên vào lớp học phần
        section.target_groups.add(group)
        
        action = "Tạo mới" if sec_created else "Cập nhật"
        self.stdout.write(f"   -> {action}: {section.section_code} ({course.name})")