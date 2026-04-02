import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# ======================
# IEEE风格设置（完全保留）
# ======================
plt.rcParams.update({
    "font.family": "Times New Roman",
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "legend.fontsize": 9,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "axes.linewidth": 0.8
})

sns.set_style("whitegrid")

# ======================
# 文件路径
# ======================
file_path = "797A-AI solution.CSV"   # 支持 csv / xlsx / xls

# ======================
# 读取数据（统一鲁棒版）
# ======================
ext = os.path.splitext(file_path)[1].lower()

if ext in [".xlsx", ".xls"]:
    df = pd.read_excel(file_path)
elif ext == ".csv":
    try:
        df = pd.read_csv(file_path, encoding="utf-8")
    except:
        try:
            df = pd.read_csv(file_path, encoding="gbk")
        except:
            df = pd.read_csv(file_path, encoding="latin1")
else:
    raise ValueError(f"不支持的文件格式: {ext}")

# 删除全空列
df = df.dropna(axis=1, how='all')

if df.shape[1] == 0:
    raise ValueError("数据为空（所有列都是空值）")

# ======================
# 输出目录
# ======================
base_name = os.path.splitext(os.path.basename(file_path))[0]
output_dir = os.path.join(os.path.dirname(file_path), base_name)
os.makedirs(output_dir, exist_ok=True)

# ======================
# 📊 指标计算函数（完全保留）
# ======================
def calc_metrics(data, suffix="", ng_count=0, total_count=0):

    if len(data) == 0:
        return {}

    q1 = np.percentile(data, 25)
    q3 = np.percentile(data, 75)

    metrics = {
        f"mean{suffix}": np.mean(data),
        # 均值：整体水平

        f"std{suffix}": np.std(data),
        # 标准差：离散程度

        f"min{suffix}": np.min(data),
        # 最小值：极限下界

        f"max{suffix}": np.max(data),
        # 最大值：极限上界

        f"median{suffix}": np.median(data),
        # 中位数：抗异常

        f"q1{suffix}": q1,
        # 25%分位

        f"q3{suffix}": q3,
        # 75%分位

        f"iqr{suffix}": q3 - q1,
        # IQR：稳健离散性

        f"count{suffix}": len(data),
        # 样本数
    }

    if suffix == "":
        fail_rate = (ng_count / total_count * 100) if total_count > 0 else 0

        metrics["ng_count"] = ng_count
        metrics["fail_rate"] = fail_rate

    return metrics

# ======================
# 📈 绘图函数（完全保留）
# ======================
def ieee_violin_plot(data_valid, data_invalid, title):

    if len(data_valid) == 0 and len(data_invalid) == 0:
        print(f"{title} 无数据")
        return None

    nonzero = data_valid[data_valid > 0]

    if len(nonzero) == 0:
        print(f"{title} 无有效非零数据")
        return None

    ymin = np.min(nonzero)
    ymax = np.max(nonzero)

    # NG统计
    ng_count = len(data_invalid)
    total_count = len(data_valid) + len(data_invalid)
    fail_rate = (ng_count / total_count * 100) if total_count > 0 else 0

    text_str = f"Guiding failed NG {ng_count}pcs\nfail rate = {fail_rate:.2f}%"

    fig, (ax_top, ax_bottom) = plt.subplots(
        2, 1,
        sharex=True,
        figsize=(3.5, 4.2),
        gridspec_kw={'height_ratios': [8, 0.6]}
    )

    # 主图
    ax_top.set_ylim(ymin, ymax)

    sns.violinplot(
        y=nonzero,
        inner=None,
        color='#4C72B0',
        linewidth=0,
        cut=0,
        ax=ax_top
    )

    for c in ax_top.collections:
        c.set_alpha(0.25)

    sns.boxplot(
        y=nonzero,
        width=0.15,
        fliersize=0,
        linewidth=0.8,
        boxprops=dict(facecolor='none', edgecolor='black'),
        whiskerprops=dict(color='black'),
        capprops=dict(color='black'),
        medianprops=dict(color='black', linewidth=1.0),
        ax=ax_top
    )

    jitter = np.random.normal(0, 0.012, size=len(nonzero))

    ax_top.scatter(
        jitter,
        nonzero,
        s=12,
        alpha=0.85,
        color='#0B3C5D',
        edgecolors='none',
        zorder=3
    )

    ax_top.text(
        0.98, 0.02,
        text_str,
        transform=ax_top.transAxes,
        ha='right',
        va='bottom',
        fontsize=7,
        bbox=dict(
            boxstyle='round,pad=0.3',
            facecolor='white',
            edgecolor='black',
            linewidth=0.5,
            alpha=0.75
        )
    )

    ax_top.set_title(title, pad=3)
    ax_top.grid(True, linestyle='--', linewidth=0.4, alpha=0.4)

    # 0区域
    ax_bottom.set_ylim(-0.05, 0.05)

    if len(data_invalid) > 0:
        ax_bottom.scatter(
            np.zeros_like(data_invalid),
            np.zeros_like(data_invalid),
            color='#8B0000',
            marker='x',
            s=22,
            alpha=0.9
        )

    ax_bottom.set_yticks([0])
    ax_bottom.set_yticklabels(['0'])
    ax_bottom.grid(True, linestyle='--', linewidth=0.4, alpha=0.4)

    # 断轴
    d = 0.008
    kwargs = dict(transform=ax_top.transAxes, color='black', clip_on=False, linewidth=0.6)

    ax_top.plot((-d, +d), (-d, +d), **kwargs)
    ax_top.plot((1-d, 1+d), (-d, +d), **kwargs)

    kwargs.update(transform=ax_bottom.transAxes)
    ax_bottom.plot((-d, +d), (1-d, 1+d), **kwargs)
    ax_bottom.plot((1-d, 1+d), (1-d, 1+d), **kwargs)

    for ax in [ax_top, ax_bottom]:
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    ax_bottom.set_xlabel(title)

    plt.tight_layout()
    return fig

# ======================
# 🚀 主循环（融合核心）
# ======================
results = []

for col in df.columns:

    print(f"处理列: {col}")

    data = pd.to_numeric(df[col], errors='coerce').dropna()

    if len(data) == 0:
        print(f"{col} 无有效数据")
        continue

    # NG定义
    invalid_mask = (data == 0)

    data_valid = data[~invalid_mask]
    data_invalid = data[invalid_mask]

    total_count = len(data)
    ng_count = len(data_invalid)

    # ======================
    # 📊 指标计算（融合）
    # ======================
    metrics_raw = calc_metrics(
        data,
        suffix="",
        ng_count=ng_count,
        total_count=total_count
    )

    metrics_removeNG = calc_metrics(
        data_valid,
        suffix="_removeNG",
        ng_count=ng_count,
        total_count=total_count
    )

    metrics = {"column": col}
    metrics.update(metrics_raw)
    metrics.update(metrics_removeNG)

    results.append(metrics)

    # ======================
    # 📈 图像生成（原样保留）
    # ======================
    title = f"{base_name}-{col}-distribution"

    fig = ieee_violin_plot(data_valid, data_invalid, title)

    if fig:
        save_path = os.path.join(output_dir, f"{base_name}_{col}.png")
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close(fig)

# ======================
# 📁 输出Excel（原逻辑）
# ======================
result_df = pd.DataFrame(results)

excel_path = os.path.join(output_dir, f"{base_name}_metrics.xlsx")
result_df.to_excel(excel_path, index=False)

print(f"✅ 全部完成：")
print(f"📊 指标: {excel_path}")
print(f"📈 图像: {output_dir}")