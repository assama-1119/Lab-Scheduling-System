# experiments/dynamic_experiment.py
import csv
import os
import sys
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments.data_generator import generate_scenario


def basic_stats(manager):
    total = len(manager.applications)
    assigned = sum(1 for a in manager.applications if a.assigned_slot != -1)
    return total, assigned, (assigned / total if total else 0)


def simulate_dynamic_adjustment(manager, seed=123):
    """
    模拟：
    1. 新增 3 个实验课申请
    2. 某个实验室临时不可用（释放其上所有课程并重新局部安排）
    3. 某位老师可用时段发生变化（释放其课程并重新局部安排）
    统计调整前后成功率、变动课程数、调整耗时。
    """
    import random
    random.seed(seed)

    t0 = time.perf_counter()

    # 先按优先级排好初始课表
    manager.reset_schedule()
    manager.priority_scheduling()

    total_before, assigned_before, rate_before = basic_stats(manager)
    before_state = {a.app_id: (a.assigned_slot, a.assigned_lab) for a in manager.applications}

    # 1. 新增 3 个申请并局部安排
    cls_pool = [c.class_id for c in manager.classes]
    teacher_pool = [t.teacher_id for t in manager.teachers]
    for i in range(3):
        app_id = f"NEW_{i+1:02d}"
        cls_id = random.choice(cls_pool)
        teacher_id = random.choice(teacher_pool)
        manager.add_application(app_id, cls_id, teacher_id)

    # 2. 模拟一个实验室临时不可用：释放该实验室所有已排课程
    if manager.labs:
        broken_lab = manager.labs[0].lab_id
        affected = []
        for app in manager.applications:
            if app.assigned_lab == broken_lab and app.assigned_slot != -1:
                slot = app.assigned_slot
                manager.lab_schedule[broken_lab][slot] = None
                manager.class_schedule[app.class_id][slot] = None
                manager.teacher_schedule[app.teacher_id][slot] = None
                app.assigned_slot = -1
                app.assigned_lab = None
                affected.append(app)

        # 将受影响课程尝试局部重排（避开该故障实验室）
        for app in affected:
            assigned = False
            for slot in range(len(manager.lab_schedule[manager.labs[0].lab_id])):
                for lab in manager.labs:
                    if lab.lab_id == broken_lab:
                        continue
                    if not manager.is_conflict(lab.lab_id, app.class_id, app.teacher_id, slot):
                        app.assigned_slot = slot
                        app.assigned_lab = lab.lab_id
                        manager.lab_schedule[lab.lab_id][slot] = app.app_id
                        manager.class_schedule[app.class_id][slot] = app.app_id
                        manager.teacher_schedule[app.teacher_id][slot] = app.app_id
                        assigned = True
                        break
                if assigned:
                    break

    # 3. 模拟教师可用时段调整（例如让第一个老师减少 5 个可用时段）
    if manager.teachers:
        t = manager.teachers[0]
        changed_slots = 0
        for s in range(len(t.available_slots) - 1, -1, -1):
            if t.available_slots[s] == 1:
                t.available_slots[s] = 0
                changed_slots += 1
                if changed_slots >= 5:
                    break

        # 若该老师已有课落在不可用时段，则解除并局部重排
        affected_teacher_apps = []
        for app in manager.applications:
            if app.teacher_id == t.teacher_id and app.assigned_slot != -1:
                if t.available_slots[app.assigned_slot] == 0:
                    slot = app.assigned_slot
                    lab_id = app.assigned_lab
                    manager.lab_schedule[lab_id][slot] = None
                    manager.class_schedule[app.class_id][slot] = None
                    manager.teacher_schedule[app.teacher_id][slot] = None
                    app.assigned_slot = -1
                    app.assigned_lab = None
                    affected_teacher_apps.append(app)

        for app in affected_teacher_apps:
            assigned = False
            for slot in range(len(t.available_slots)):
                if t.available_slots[slot] == 0:
                    continue
                for lab in manager.labs:
                    if not manager.is_conflict(lab.lab_id, app.class_id, app.teacher_id, slot):
                        app.assigned_slot = slot
                        app.assigned_lab = lab.lab_id
                        manager.lab_schedule[lab.lab_id][slot] = app.app_id
                        manager.class_schedule[app.class_id][slot] = app.app_id
                        manager.teacher_schedule[app.teacher_id][slot] = app.app_id
                        assigned = True
                        break
                if assigned:
                    break

    t1 = time.perf_counter()

    total_after, assigned_after, rate_after = basic_stats(manager)
    changed_count = 0
    for app in manager.applications:
        old = before_state.get(app.app_id)
        new = (app.assigned_slot, app.assigned_lab)
        if old != new:
            changed_count += 1

    return {
        'total_before': total_before,
        'assigned_before': assigned_before,
        'rate_before': round(rate_before, 4),
        'total_after': total_after,
        'assigned_after': assigned_after,
        'rate_after': round(rate_after, 4),
        'changed_count': changed_count,
        'adjust_time': round(t1 - t0, 6),
    }


def main():
    os.makedirs('experiments/results', exist_ok=True)
    csv_path = 'experiments/results/dynamic_results.csv'
    rows = []

    print(f"{'班级规模':<10}{'冲突等级':<10}{'调整前成功率':<14}{'调整后成功率':<14}{'变动课程数':<12}{'调整耗时(s)'}")
    print("-" * 80)

    for n in [10, 20, 50]:
        for level in ['low', 'medium', 'high']:
            manager = generate_scenario(n, level, seed=42)
            res = simulate_dynamic_adjustment(manager)
            print(f"{n:<12}{level:<12}{res['rate_before']:<16}{res['rate_after']:<16}{res['changed_count']:<14}{res['adjust_time']}")
            rows.append({'num_classes': n, 'conflict_level': level, **res})

    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\n动态调整实验结果已保存到：{csv_path}")


if __name__ == '__main__':
    main()