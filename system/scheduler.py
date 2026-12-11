# cypher/scheduler.py
import csv
import time
from .entities import Lab, ClassInfo,TOTAL_SLOTS,Teacher,Application
from .heap import MaxHeap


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

    def fcfs_scheduling(self):
        """
        先到先服务（FCFS）贪心排课算法
        """
        success_count = 0
        fail_count = 0

        # 遍历所有申请单（按传入顺序）
        for app in self.applications:
            assigned = False  # 标记这单是否排课成功

            # 遍历所有时段
            for slot in range(TOTAL_SLOTS):
                # 遍历所有实验室
                for lab in self.labs:
                    # 如果没冲突
                    if not self.is_conflict(lab.lab_id, app.class_id, app.teacher_id, slot):
                        # 1. 记录排课结果到申请单
                        app.assigned_slot = slot
                        app.assigned_lab = lab.lab_id

                        # 2. 更新三个占用表
                        self.lab_schedule[lab.lab_id][slot] = app.app_id
                        self.class_schedule[app.class_id][slot] = app.app_id
                        self.teacher_schedule[app.teacher_id][slot] = app.app_id

                        assigned = True
                        success_count += 1
                        break  # 一旦找到位置排下，跳出实验室循环

                if assigned:
                    break  # 跳出时段循环，去排下一张申请单

            if not assigned:
                fail_count += 1

        print(f"排课结束！成功: {success_count} 单, 失败: {fail_count} 单。")

    def priority_scheduling(self):
        """
        基于最大堆的优先级排课算法
        """
        start_time = time.time()
        heap = MaxHeap()

        # 1. 计算每个申请的优先级，并插入最大堆
        for app in self.applications:
            # 查找对应的班级和老师
            cls = next((c for c in self.classes if c.class_id == app.class_id), None)
            teacher = next((t for t in self.teachers if t.teacher_id == app.teacher_id), None)

            # 如果数据异常，跳过
            if not cls or not teacher:
                continue

            # 计算老师有多少个可用时段
            available_count = sum(teacher.available_slots)

            # 自定义优先级公式（班级人数占大头，老师可用时段越少优先级越高）
            score = (cls.student_count * 10) + ((TOTAL_SLOTS - available_count) * 5)
            app.priority_score = score

            # 丢进最大堆
            heap.insert(app)

        # 2. 从堆中依次取出（每次取出的都是当前最迫切的申请）
        success_count = 0
        fail_count = 0

        while not heap.is_empty():
            app = heap.extract_max()
            assigned = False

            # 依然找最早的空位
            for slot in range(TOTAL_SLOTS):
                for lab in self.labs:
                    if not self.is_conflict(lab.lab_id, app.class_id, app.teacher_id, slot):
                        app.assigned_slot = slot
                        app.assigned_lab = lab.lab_id

                        self.lab_schedule[lab.lab_id][slot] = app.app_id
                        self.class_schedule[app.class_id][slot] = app.app_id
                        self.teacher_schedule[app.teacher_id][slot] = app.app_id

                        assigned = True
                        success_count += 1
                        break
                if assigned:
                    break

            # ⚠️ 注意这里的缩进：必须和 app = heap.extract_max() 对齐，在 while 循环内部
            if not assigned:
                fail_count += 1

        # ⚠️ 注意这里的缩进：必须和 while 循环平齐，在 def 内部
        end_time = time.time()
        print(f"优先级排课结束！成功: {success_count} 单, 失败: {fail_count} 单。")
        print(f"优先级算法耗时: {end_time - start_time:.4f} 秒")

        return end_time - start_time

    def reset_schedule(self):
        """清空当前的所有排课结果，恢复成未排课状态"""
        # 1. 重置所有申请单的状态
        for app in self.applications:
            app.assigned_slot = -1
            app.assigned_lab = None

        # 2. 重置所有的二维占用表
        for lab in self.labs:
            self.lab_schedule[lab.lab_id] = [None] * TOTAL_SLOTS
        for cls in self.classes:
            self.class_schedule[cls.class_id] = [None] * TOTAL_SLOTS
        for teacher in self.teachers:
            self.teacher_schedule[teacher.teacher_id] = [None] * TOTAL_SLOTS
        print("排课状态已清空！")

    def cancel_application(self, app_id):
        """取消某个实验课申请，并释放其占用的时段"""
        app_to_cancel = next((a for a in self.applications if a.app_id == app_id), None)
        if not app_to_cancel:
            print(f"找不到申请单：{app_id}")
            return False

        if app_to_cancel.assigned_slot != -1:
            slot = app_to_cancel.assigned_slot
            lab_id = app_to_cancel.assigned_lab
            self.lab_schedule[lab_id][slot] = None
            self.class_schedule[app_to_cancel.class_id][slot] = None
            self.teacher_schedule[app_to_cancel.teacher_id][slot] = None

        self.applications.remove(app_to_cancel)
        print(f"成功取消申请：{app_id}")
        return True

    def add_application(self, app_id, class_id, teacher_id):
        """新增一个实验课申请（局部调整）"""
        if not any(c.class_id == class_id for c in self.classes):
            print(f"新增失败：不存在班级 {class_id}")
            return False
        if not any(t.teacher_id == teacher_id for t in self.teachers):
            print(f"新增失败：不存在教师 {teacher_id}")
            return False

        new_app = Application(app_id, class_id, teacher_id)
        self.applications.append(new_app)
        print(f"成功新增申请：{app_id}")

        assigned = False
        for slot in range(TOTAL_SLOTS):
            for lab in self.labs:
                if not self.is_conflict(lab.lab_id, new_app.class_id, new_app.teacher_id, slot):
                    new_app.assigned_slot = slot
                    new_app.assigned_lab = lab.lab_id
                    self.lab_schedule[lab.lab_id][slot] = new_app.app_id
                    self.class_schedule[new_app.class_id][slot] = new_app.app_id
                    self.teacher_schedule[new_app.teacher_id][slot] = new_app.app_id
                    assigned = True
                    print(f"  -> 局部调整成功，自动排入时段 {slot}，实验室 {lab.lab_id}")
                    break
            if assigned: break

        if not assigned:
            print(f"  -> 局部调整失败，当前无可用时段，需人工干预或全局重排。")
        return True