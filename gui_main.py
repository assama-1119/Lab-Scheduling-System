# gui_main.py
import csv
import os
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog

from system.scheduler import SchedulingManager
from system.entities import Application, TOTAL_SLOTS


def slot_to_str(slot):
    """将 0~29 的时段索引转换成可读的周次、星期、时段"""
    if slot < 0 or slot >= TOTAL_SLOTS:
        return "未排课"
    days = ['周一', '周二', '周三', '周四', '周五']
    periods = ['上午', '下午', '晚上']
    week = slot // 15 + 1          # 每周 5天 * 3时段 = 15
    rem = slot % 15
    day = rem // 3
    period = rem % 3
    return f"第{week}周 {days[day]} {periods[period]}"


class SchedulingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("实验室智能排课系统 - 算法与数据结构设计")
        self.root.geometry("1150x720")

        self.manager = SchedulingManager()
        self.last_cost = 0.0
        self.last_algo = "未运行"

        self.build_ui()
        self.load_data()
        self.refresh_all()

    # ---------------- UI 构建 ----------------
    def build_ui(self):
        # 顶部操作栏
        top = ttk.Frame(self.root, padding=8)
        top.pack(fill=tk.X)

        ttk.Button(top, text="重新加载数据", command=self.load_data).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="执行 FCFS 排课", command=self.run_fcfs).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="执行 优先级排课", command=self.run_priority).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="清空排课", command=self.clear_schedule).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="新增申请", command=self.add_application_dialog).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="取消申请", command=self.cancel_application_dialog).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="模拟实验室故障", command=self.simulate_lab_fault).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="模拟教师调时", command=self.simulate_teacher_adjust).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="导出课表CSV", command=self.export_csv).pack(side=tk.RIGHT, padx=4)

        # 查询栏
        query_frame = ttk.LabelFrame(self.root, text="课表查询", padding=6)
        query_frame.pack(fill=tk.X, padx=8, pady=4)

        self.filter_type = tk.StringVar(value="全部")
        ttk.Label(query_frame, text="查询条件:").pack(side=tk.LEFT, padx=4)
        self.filter_combo = ttk.Combobox(
            query_frame,
            textvariable=self.filter_type,
            values=["全部", "按实验室", "按班级", "按教师"],
            width=12,
            state="readonly"
        )
        self.filter_combo.pack(side=tk.LEFT, padx=4)
        self.filter_combo.bind("<<ComboboxSelected>>", self.on_filter_type_change)

        self.filter_value = tk.StringVar()
        self.value_combo = ttk.Combobox(query_frame, textvariable=self.filter_value, width=18)
        self.value_combo.pack(side=tk.LEFT, padx=4)

        ttk.Button(query_frame, text="查询", command=self.refresh_table).pack(side=tk.LEFT, padx=4)
        ttk.Button(query_frame, text="显示全部", command=self.reset_filter).pack(side=tk.LEFT, padx=4)

        # 主体 Notebook
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        # Tab1 排课结果表格
        tab1 = ttk.Frame(notebook)
        notebook.add(tab1, text="排课结果查询")

        columns = ("app_id", "class_id", "student_count", "teacher_id", "lab_id", "slot", "status")
        self.tree = ttk.Treeview(tab1, columns=columns, show="headings", height=18)
        headers = {
            "app_id": ("申请ID", 90),
            "class_id": ("班级", 100),
            "student_count": ("人数", 60),
            "teacher_id": ("教师", 80),
            "lab_id": ("实验室", 90),
            "slot": ("上课时段", 180),
            "status": ("状态/备注", 180),
        }
        for col, (text, width) in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor=tk.CENTER)

        vsb = ttk.Scrollbar(tab1, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # Tab2 实验室占用网格
        tab2 = ttk.Frame(notebook)
        notebook.add(tab2, text="实验室占用情况")

        self.canvas = tk.Canvas(tab2, bg="white", height=420)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # 底部状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W, padding=4)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    # ---------------- 数据与刷新 ----------------
    def load_data(self):
        self.manager = SchedulingManager()
        try:
            self.manager.load_labs_from_csv("data/labs.csv")
            self.manager.load_classes_from_csv("data/classes.csv")
            self.manager.load_teachers_from_csv("data/teachers.csv")
            self.manager.load_applications_from_csv("data/applications.csv")
            self.status_var.set(
                f"数据加载成功：实验室 {len(self.manager.labs)} 个，"
                f"班级 {len(self.manager.classes)} 个，"
                f"教师 {len(self.manager.teachers)} 人，"
                f"申请 {len(self.manager.applications)} 条"
            )
        except Exception as e:
            messagebox.showerror("数据加载失败", f"请检查 data 文件夹下的 CSV 文件：\n{e}")
            self.status_var.set("数据加载失败")
        self.refresh_all()

    def on_filter_type_change(self, event=None):
        t = self.filter_type.get()
        self.filter_value.set("")
        if t == "按实验室":
            self.value_combo['values'] = [l.lab_id for l in self.manager.labs]
        elif t == "按班级":
            self.value_combo['values'] = [c.class_id for c in self.manager.classes]
        elif t == "按教师":
            self.value_combo['values'] = [t_.teacher_id for t_ in self.manager.teachers]
        else:
            self.value_combo['values'] = []

    def reset_filter(self):
        self.filter_type.set("全部")
        self.filter_value.set("")
        self.value_combo['values'] = []
        self.refresh_table()

    def refresh_all(self):
        self.refresh_table()
        self.draw_occupancy()
        self.update_stats()

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        ftype = self.filter_type.get()
        fval = self.filter_value.get().strip()

        class_map = {c.class_id: c for c in self.manager.classes}

        for app in self.manager.applications:
            if ftype == "按实验室" and fval:
                if app.assigned_lab != fval and not (app.assigned_slot == -1 and fval == ""):
                    continue
            elif ftype == "按班级" and fval:
                if app.class_id != fval:
                    continue
            elif ftype == "按教师" and fval:
                if app.teacher_id != fval:
                    continue

            cls = class_map.get(app.class_id)
            stu_cnt = cls.student_count if cls else "-"

            if app.assigned_slot != -1:
                lab_id = app.assigned_lab
                slot_str = slot_to_str(app.assigned_slot)
                status = "排课成功"
            else:
                lab_id = "-"
                slot_str = "-"
                status = "排课失败/未排"

            self.tree.insert("", tk.END, values=(
                app.app_id, app.class_id, stu_cnt, app.teacher_id, lab_id, slot_str, status
            ))

    def update_stats(self):
        total = len(self.manager.applications)
        success = sum(1 for a in self.manager.applications if a.assigned_slot != -1)
        rate = (success / total * 100) if total else 0
        self.status_var.set(
            f"当前算法: {self.last_algo} | 耗时: {self.last_cost:.4f}s | "
            f"申请总数: {total} | 排课成功: {success} | 满足率: {rate:.1f}%"
        )

    def draw_occupancy(self):
        self.canvas.delete("all")
        labs = self.manager.labs
        if not labs:
            self.canvas.create_text(400, 200, text="暂无实验室数据")
            return

        cell_w = 28
        cell_h = 26
        left_margin = 90
        top_margin = 50

        # 画时段表头（每 3 个时段一格：上午/下午/晚上）
        for day in range(10):
            x0 = left_margin + day * 3 * cell_w
            x1 = x0 + 3 * cell_w
            week = day // 5 + 1
            weekday = ['一', '二', '三', '四', '五'][day % 5]
            self.canvas.create_rectangle(x0, top_margin - 24, x1, top_margin, fill="#e6f0ff", outline="#999")
            self.canvas.create_text((x0 + x1) / 2, top_margin - 12, text=f"第{week}周周{weekday}", font=("微软雅黑", 8))

        # 画每个时段的细分文字
        for slot in range(TOTAL_SLOTS):
            col = slot
            x0 = left_margin + col * cell_w
            x1 = x0 + cell_w
            y0 = top_margin
            y1 = y0 + 18
            period_txt = ['上', '下', '晚'][slot % 3]
            self.canvas.create_rectangle(x0, y0, x1, y1, fill="#f5f5f5", outline="#ddd")
            self.canvas.create_text((x0 + x1) / 2, (y0 + y1) / 2, text=period_txt, font=("微软雅黑", 7))

        # 画每个实验室每一行
        start_y = top_margin + 22
        for row_idx, lab in enumerate(labs):
            y0 = start_y + row_idx * cell_h
            y1 = y0 + cell_h
            self.canvas.create_text(45, (y0 + y1) / 2, text=f"{lab.lab_id}({lab.capacity})", font=("微软雅黑", 9))

            for slot in range(TOTAL_SLOTS):
                x0 = left_margin + slot * cell_w
                x1 = x0 + cell_w
                occupied = self.manager.lab_schedule[lab.lab_id][slot] is not None
                color = "#7cc4ff" if occupied else "#ffffff"
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="#ccc")
                if occupied:
                    app_id = self.manager.lab_schedule[lab.lab_id][slot]
                    self.canvas.create_text((x0 + x1) / 2, (y0 + y1) / 2, text="●", fill="#0b4f9c", font=("Arial", 8))

    # ---------------- 排课与操作 ----------------
    def run_fcfs(self):
        t0 = time.perf_counter()
        self.manager.fcfs_scheduling()
        self.last_cost = time.perf_counter() - t0
        self.last_algo = "FCFS贪心"
        self.refresh_all()

    def run_priority(self):
        t0 = time.perf_counter()
        self.manager.priority_scheduling()
        self.last_cost = time.perf_counter() - t0
        self.last_algo = "优先级(最大堆)"
        self.refresh_all()

    def clear_schedule(self):
        self.manager.reset_schedule()
        self.last_algo = "未运行"
        self.last_cost = 0.0
        self.refresh_all()

    def add_application_dialog(self):
        app_id = simpledialog.askstring("新增申请", "请输入申请ID（如 APP99）:")
        if not app_id:
            return
        cls_id = simpledialog.askstring("新增申请", "请输入班级ID（如 B240412）:")
        if not cls_id:
            return
        teacher_id = simpledialog.askstring("新增申请", "请输入教师ID（如 T01）:")
        if not teacher_id:
            return
        self.manager.add_application(app_id, cls_id, teacher_id)
        self.refresh_all()

    def cancel_application_dialog(self):
        app_id = simpledialog.askstring("取消申请", "请输入要取消的申请ID（如 APP01）:")
        if not app_id:
            return
        self.manager.cancel_application(app_id)
        self.refresh_all()

    def simulate_lab_fault(self):
        if not self.manager.labs:
            return
        lab_ids = [l.lab_id for l in self.manager.labs]
        broken_lab = simpledialog.askstring(
            "模拟实验室故障",
            f"请输入故障实验室ID（可选：{', '.join(lab_ids)}）:"
        )
        if not broken_lab or broken_lab not in lab_ids:
            messagebox.showwarning("提示", "实验室ID无效")
            return

        affected = []
        for app in self.manager.applications:
            if app.assigned_lab == broken_lab and app.assigned_slot != -1:
                slot = app.assigned_slot
                self.manager.lab_schedule[broken_lab][slot] = None
                self.manager.class_schedule[app.class_id][slot] = None
                self.manager.teacher_schedule[app.teacher_id][slot] = None
                app.assigned_slot = -1
                app.assigned_lab = None
                affected.append(app)

        # 局部重排受影响课程
        for app in affected:
            assigned = False
            for slot in range(TOTAL_SLOTS):
                for lab in self.manager.labs:
                    if lab.lab_id == broken_lab:
                        continue
                    if not self.manager.is_conflict(lab.lab_id, app.class_id, app.teacher_id, slot):
                        app.assigned_slot = slot
                        app.assigned_lab = lab.lab_id
                        self.manager.lab_schedule[lab.lab_id][slot] = app.app_id
                        self.manager.class_schedule[app.class_id][slot] = app.app_id
                        self.manager.teacher_schedule[app.teacher_id][slot] = app.app_id
                        assigned = True
                        break
                if assigned:
                    break

        self.refresh_all()
        messagebox.showinfo("故障模拟完成", f"实验室 {broken_lab} 故障，受影响课程 {len(affected)} 门，已尝试局部重排。")

    def simulate_teacher_adjust(self):
        if not self.manager.teachers:
            return
        teacher_ids = [t.teacher_id for t in self.manager.teachers]
        teacher_id = simpledialog.askstring(
            "模拟教师调时",
            f"请输入要调整的教师ID（可选：{', '.join(teacher_ids)}）:"
        )
        if not teacher_id:
            return
        teacher = next((t for t in self.manager.teachers if t.teacher_id == teacher_id), None)
        if not teacher:
            messagebox.showwarning("提示", "教师ID无效")
            return

        # 随机将最后几个可用时段设为不可用
        changed = 0
        for s in range(TOTAL_SLOTS - 1, -1, -1):
            if teacher.available_slots[s] == 1:
                teacher.available_slots[s] = 0
                changed += 1
                if changed >= 5:
                    break

        # 释放冲突课程
        affected = []
        for app in self.manager.applications:
            if app.teacher_id == teacher_id and app.assigned_slot != -1:
                if teacher.available_slots[app.assigned_slot] == 0:
                    slot = app.assigned_slot
                    lab_id = app.assigned_lab
                    self.manager.lab_schedule[lab_id][slot] = None
                    self.manager.class_schedule[app.class_id][slot] = None
                    self.manager.teacher_schedule[app.teacher_id][slot] = None
                    app.assigned_slot = -1
                    app.assigned_lab = None
                    affected.append(app)

        # 局部重排
        for app in affected:
            assigned = False
            for slot in range(TOTAL_SLOTS):
                if teacher.available_slots[slot] == 0:
                    continue
                for lab in self.manager.labs:
                    if not self.manager.is_conflict(lab.lab_id, app.class_id, app.teacher_id, slot):
                        app.assigned_slot = slot
                        app.assigned_lab = lab.lab_id
                        self.manager.lab_schedule[lab.lab_id][slot] = app.app_id
                        self.manager.class_schedule[app.class_id][slot] = app.app_id
                        self.manager.teacher_schedule[app.teacher_id][slot] = app.app_id
                        assigned = True
                        break
                if assigned:
                    break

        self.refresh_all()
        messagebox.showinfo("调时完成", f"教师 {teacher_id} 减少 {changed} 个可用时段，受影响课程 {len(affected)} 门。")

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV文件", "*.csv")],
            initialfile="排课结果导出.csv"
        )
        if not path:
            return
        class_map = {c.class_id: c for c in self.manager.classes}
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["申请ID", "班级", "人数", "教师", "实验室", "时段索引", "上课时段", "状态"])
            for app in self.manager.applications:
                cls = class_map.get(app.class_id)
                writer.writerow([
                    app.app_id,
                    app.class_id,
                    cls.student_count if cls else "",
                    app.teacher_id,
                    app.assigned_lab if app.assigned_lab else "-",
                    app.assigned_slot,
                    slot_to_str(app.assigned_slot) if app.assigned_slot != -1 else "-",
                    "排课成功" if app.assigned_slot != -1 else "排课失败/未排"
                ])
        messagebox.showinfo("导出成功", f"课表已导出到：\n{path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = SchedulingGUI(root)
    root.mainloop()