# main.py
from system.scheduler import SchedulingManager
def print_schedule_table(manager):
    print("\n" + "=" * 40)
    print("当前课表状态：")
    for app in manager.applications:
        if app.assigned_slot != -1:
            print(
                f" - [{app.app_id}] 班级:{app.class_id} | 老师:{app.teacher_id} -> 实验室:{app.assigned_lab}, 时段:{app.assigned_slot}")
        else:
            print(f" - [{app.app_id}] 班级:{app.class_id} | 老师:{app.teacher_id} -> 排课失败/未排课")
    print("=" * 40 + "\n")


def main():
    print("启动排课系统全流程验证...")
    manager = SchedulingManager()

    try:
        manager.load_labs_from_csv("data/labs.csv")
        manager.load_classes_from_csv("data/classes.csv")
        manager.load_teachers_from_csv("data/teachers.csv")
        manager.load_applications_from_csv("data/applications.csv")
        print("数据加载成功！\n")
    except Exception as e:
        print(f"数据加载失败，请检查 CSV 文件: {e}")
        return

    print("-" * 40)
    print("测试 1: 执行 FCFS 贪心排课")
    manager.fcfs_scheduling()
    print_schedule_table(manager)

    print("-" * 40)
    print("测试 2: 清空课表，执行 优先级(最大堆) 排课")
    manager.reset_schedule()
    manager.priority_scheduling()
    print_schedule_table(manager)

    print("-" * 40)
    print("测试 3: 模拟取消申请 APP01")
    manager.cancel_application("APP01")
    print_schedule_table(manager)

    print("-" * 40)
    print("测试 4: 模拟新增申请 APP99 (B240412班级, T02老师)")
    manager.add_application("APP99", "B240412", "T02")
    print_schedule_table(manager)


if __name__ == "__main__":
    main()
