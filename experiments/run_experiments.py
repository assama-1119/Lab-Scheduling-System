# experiments/run_experiments.py
import csv
import os
import sys
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments.data_generator import generate_scenario
from system.entities import TOTAL_SLOTS


def evaluate(manager):
    """统计排课结果指标"""
    total_apps = len(manager.applications)
    assigned_apps = [a for a in manager.applications if a.assigned_slot != -1]
    success_count = len(assigned_apps)
    satisfaction_rate = success_count / total_apps if total_apps else 0

    # 班级完成率：每班至少排上4次算完成（任务书要求4~8次）
    class_assigned_count = {}
    for a in assigned_apps:
        class_assigned_count[a.class_id] = class_assigned_count.get(a.class_id, 0) + 1
    completed_classes = sum(1 for c in manager.classes if class_assigned_count.get(c.class_id, 0) >= 4)
    class_completion_rate = completed_classes / len(manager.classes) if manager.classes else 0

    # 教师期望时段达成率
    preferred_apps = [a for a in assigned_apps if a.preferred_slot != -1]
    if preferred_apps:
        preferred_hit = sum(1 for a in preferred_apps if a.assigned_slot == a.preferred_slot)
        preferred_rate = preferred_hit / len(preferred_apps)
    else:
        preferred_rate = 0

    # 实验室座位利用率（已排课程占用座位 / 所用实验室容量总和）
    used_seats = 0
    used_capacity = 0
    for a in assigned_apps:
        cls = next(c for c in manager.classes if c.class_id == a.class_id)
        lab = next(l for l in manager.labs if l.lab_id == a.assigned_lab)
        used_seats += cls.student_count
        used_capacity += lab.capacity
    seat_utilization = used_seats / used_capacity if used_capacity else 0

    return {
        'total_apps': total_apps,
        'success_count': success_count,
        'satisfaction_rate': round(satisfaction_rate, 4),
        'class_completion_rate': round(class_completion_rate, 4),
        'preferred_rate': round(preferred_rate, 4),
        'seat_utilization': round(seat_utilization, 4),
    }


def run_one_case(num_classes, conflict_level):
    results = {}

    # 1. 跑 FCFS
    m1 = generate_scenario(num_classes, conflict_level, seed=42)
    t1 = time.perf_counter()
    m1.fcfs_scheduling()
    cost1 = time.perf_counter() - t1
    r1 = evaluate(m1)
    r1['time'] = round(cost1, 6)
    r1['algorithm'] = 'FCFS'
    results['FCFS'] = r1

    # 2. 重新生成相同场景，跑优先级
    m2 = generate_scenario(num_classes, conflict_level, seed=42)
    t2 = time.perf_counter()
    m2.priority_scheduling()
    cost2 = time.perf_counter() - t2
    r2 = evaluate(m2)
    r2['time'] = round(cost2, 6)
    r2['algorithm'] = 'Priority'
    results['Priority'] = r2

    return results


def main():
    os.makedirs('experiments/results', exist_ok=True)
    csv_path = 'experiments/results/performance_results.csv'

    all_rows = []
    print(f"{'班级数':<6}{'冲突等级':<10}{'算法':<10}{'总申请':<8}{'满足率':<10}{'班级完成率':<12}{'期望达成率':<12}{'座位利用率':<12}{'耗时(s)'}")
    print("-" * 100)

    for num_classes in [10, 20, 50]:
        for level in ['low', 'medium', 'high']:
            res = run_one_case(num_classes, level)
            for algo in ['FCFS', 'Priority']:
                r = res[algo]
                print(f"{num_classes:<8}{level:<12}{algo:<12}{r['total_apps']:<10}"
                      f"{r['satisfaction_rate']:<12}{r['class_completion_rate']:<14}"
                      f"{r['preferred_rate']:<14}{r['seat_utilization']:<14}{r['time']}")
                all_rows.append({
                    'num_classes': num_classes,
                    'conflict_level': level,
                    'algorithm': algo,
                    **r
                })

    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"\n实验结果已保存到：{csv_path}")


if __name__ == "__main__":
    main()