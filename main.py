#cypher/main.py
# main.py
from system.scheduler import SchedulingManager
def main():
    print("实验室排课系统")

    # 实例化大管家
    manager = SchedulingManager()

    # 尝试读取数据
    try:
        manager.load_labs_from_csv("data/labs.csv")
        manager.load_classes_from_csv("data/classes.csv")
        print("数据读取成功！\n")
    except FileNotFoundError:
        print("无课程信息。")
        return
    print(f"加载了 {len(manager.labs)} 个实验室：")
    for lab in manager.labs:
        print(f"  - {lab.lab_id}, 容量: {lab.capacity}人")

    print(f"\n加载了 {len(manager.classes)} 个班级：")
    for cls in manager.classes:
        print(f"  - {cls.class_id}, 人数: {cls.student_count}人")

    # 验证二维数组（占用表）是否初始化成功
    print("\n验证二维占用数组：")
    print(f"  LAB01 的初始占用表: {manager.lab_schedule['LAB01']}")
    print(f"  B240412 的初始占用表: {manager.class_schedule['B240412']}")


if __name__ == "__main__":
    main()

