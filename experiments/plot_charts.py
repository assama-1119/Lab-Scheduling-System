# experiments/plot_charts.py
import csv
import os
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

CSV_PATH = 'experiments/results/performance_results.csv'
OUT_DIR = 'experiments/results/charts'


def load_data():
    rows = []
    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            r['num_classes'] = int(r['num_classes'])
            for k in ['satisfaction_rate', 'class_completion_rate', 'preferred_rate', 'seat_utilization', 'time']:
                r[k] = float(r[k])
            rows.append(r)
    return rows


def plot_metric(rows, metric, title, ylabel, filename, is_time=False):
    os.makedirs(OUT_DIR, exist_ok=True)
    classes = [10, 20, 50]
    levels = ['low', 'medium', 'high']
    level_names = {'low': '低冲突', 'medium': '中冲突', 'high': '高冲突'}
    algos = ['FCFS', 'Priority']
    algo_names = {'FCFS': 'FCFS贪心', 'Priority': '优先级(最大堆)'}
    markers = {'FCFS': 'o', 'Priority': 's'}

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), sharey=True)
    for ax, level in zip(axes, levels):
        for algo in algos:
            xs, ys = [], []
            for n in classes:
                match = [r for r in rows if r['num_classes'] == n and r['conflict_level'] == level and r['algorithm'] == algo]
                if match:
                    xs.append(n)
                    ys.append(match[0][metric])
            ax.plot(xs, ys, marker=markers[algo], label=algo_names[algo])
        ax.set_title(f"{level_names[level]}")
        ax.set_xlabel("班级规模")
        ax.set_xticks(classes)
        ax.grid(True, linestyle='--', alpha=0.5)
        if not is_time:
            ax.set_ylim(0, 1.05)

    axes[0].set_ylabel(ylabel)
    axes[0].legend()
    fig.suptitle(title)
    fig.tight_layout()
    save_path = os.path.join(OUT_DIR, filename)
    fig.savefig(save_path, dpi=150)
    plt.close(fig)
    print(f"已保存图表：{save_path}")


def main():
    if not os.path.exists(CSV_PATH):
        print(f"找不到 {CSV_PATH}，请先运行 run_experiments.py")
        return
    rows = load_data()

    plot_metric(rows, 'satisfaction_rate', '实验课申请满足率对比', '满足率', 'satisfaction_rate.png')
    plot_metric(rows, 'class_completion_rate', '班级排课完成率对比', '完成率', 'class_completion_rate.png')
    plot_metric(rows, 'preferred_rate', '教师期望时段达成率对比', '达成率', 'preferred_rate.png')
    plot_metric(rows, 'seat_utilization', '实验室座位利用率对比', '利用率', 'seat_utilization.png')
    plot_metric(rows, 'time', '算法运行耗时对比', '耗时(秒)', 'runtime.png', is_time=True)


if __name__ == '__main__':
    main()