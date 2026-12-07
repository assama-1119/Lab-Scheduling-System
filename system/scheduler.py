# cypher/scheduler.py
import csv
from .entities import Lab, ClassInfo,TOTAL_SLOTS,Teacher,Application


class SchedulingManager:
    def __init__(self):
        self.labs = []  # 存所有实验室对象
        self.classes = []  # 存所有班级对象
        self.teachers = []
        self.applications = []

        self.lab_schedule = {}
        self.class_schedule = {}
        self.teacher_schedule = {}

    def load_labs_from_csv(self, filepath):

        with open(filepath, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  #

            # 逐行读取
            for row in reader:
                if not row: continue
                # 实例化 Lab 对象
                lab = Lab(row[0], int(row[1]))
                self.labs.append(lab)


                self.lab_schedule[lab.lab_id] = [None] * TOTAL_SLOTS


    def load_classes_from_csv(self, filepath):
        with open(filepath, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if not row: continue

                cls = ClassInfo(row[0], int(row[1]))
                self.classes.append(cls)

                # 初始化班级的占用状态：20个时段，全是 None
                self.class_schedule[cls.class_id] = [None] * TOTAL_SLOTS
    def load_teachers_from_csv(self, filepath):
        with open(filepath, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if not row: continue
                teacher = Teacher(row[0])
                self.teachers.append(teacher)
                self.teacher_schedule[teacher.teacher_id] = [None] * TOTAL_SLOTS

    def load_applications_from_csv(self, filepath):
        with open(filepath, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if not row: continue
                # 申请单包含：申请ID, 班级ID, 教师ID
                app = Application(row[0], row[1], row[2])
                self.applications.append(app)
    def is_conflict(self, lab_id, class_id, teacher_id, slot):

        lab = next((l for l in self.labs if l.lab_id == lab_id), None)
        cls = next((c for c in self.classes if c.class_id == class_id), None)
        if lab.capacity < cls.student_count:
            return True

        if self.lab_schedule[lab_id][slot] is not None:
            return True

        if self.class_schedule[class_id][slot] is not None:
            return True

        if self.teacher_schedule[teacher_id][slot] is not None:
            return True

        # available_slots 为 0 表示没空
        teacher = next((t for t in self.teachers if t.teacher_id == teacher_id), None)
        if teacher.available_slots[slot] == 0:
            return True

        # 所有检查都通过，无冲突
        return False