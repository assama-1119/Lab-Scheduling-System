# experiments/data_generator.py
import random
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from system.scheduler import SchedulingManager
from system.entities import Lab, ClassInfo, Teacher, Application, TOTAL_SLOTS


def generate_scenario(num_classes, conflict_level='medium', seed=42):

    random.seed(seed)
    manager = SchedulingManager()

    # 1. 生成实验室（不同冲突等级实验室数量不同）
    if conflict_level == 'low':
        num_labs = max(5, num_classes // 4)
        lab_capacities = [60, 80, 100, 120]
    elif conflict_level == 'medium':
        num_labs = max(3, num_classes // 7)
        lab_capacities = [50, 60, 80]
    else:  # high
        num_labs = max(2, num_classes // 12)
        lab_capacities = [45, 55, 65]

    for i in range(num_labs):
        cap = lab_capacities[i % len(lab_capacities)]
        lab_id = f"LAB{i+1:02d}"
        manager.labs.append(Lab(lab_id, cap))
        manager.lab_schedule[lab_id] = [None] * TOTAL_SLOTS

    # 2. 生成班级（每班人数35~65）
    for i in range(num_classes):
        class_id = f"B{240400 + i}"
        students = random.randint(35, 65)
        manager.classes.append(ClassInfo(class_id, students))
        manager.class_schedule[class_id] = [None] * TOTAL_SLOTS

    # 3. 生成教师（每个老师带若干班级）
    num_teachers = max(2, num_classes // 3)
    for i in range(num_teachers):
        teacher_id = f"T{i+1:02d}"
        teacher = Teacher(teacher_id)

        # 根据冲突等级设置教师可用时段比例
        if conflict_level == 'low':
            avail_prob = 0.9
        elif conflict_level == 'medium':
            avail_prob = 0.65
        else:
            avail_prob = 0.4

        teacher.available_slots = [1 if random.random() < avail_prob else 0 for _ in range(TOTAL_SLOTS)]
        # 防止老师完全没空
        if sum(teacher.available_slots) < 3:
            for s in random.sample(range(TOTAL_SLOTS), 3):
                teacher.available_slots[s] = 1

        manager.teachers.append(teacher)
        manager.teacher_schedule[teacher_id] = [None] * TOTAL_SLOTS

    # 4. 生成实验课申请（每个班4~8次）
    app_counter = 1
    for cls in manager.classes:
        times = random.randint(4, 8)
        for _ in range(times):
            teacher = random.choice(manager.teachers)
            app_id = f"APP{app_counter:04d}"
            app = Application(app_id, cls.class_id, teacher.teacher_id)

            # 从老师可用时段中随机选一个作为期望时段
            avail = [s for s, v in enumerate(teacher.available_slots) if v == 1]
            if avail and random.random() < 0.7:
                app.preferred_slot = random.choice(avail)

            manager.applications.append(app)
            app_counter += 1

    # 5. 控制申请顺序：制造对 FCFS 不利的顺序
    if conflict_level in ('medium', 'high'):
        def difficulty(app):
            cls = next(c for c in manager.classes if c.class_id == app.class_id)
            teacher = next(t for t in manager.teachers if t.teacher_id == app.teacher_id)
            avail_count = sum(teacher.available_slots)
            return (cls.student_count * 10) + ((TOTAL_SLOTS - avail_count) * 5)
        # 难度低的排在前面（FCFS 先占坑），难度高的放后面
        manager.applications.sort(key=difficulty)

    return manager