"""
电商平台用户行为分析 - EDA探索性数据分析
从CSV读取数据，生成9张分析图表
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
import numpy as np

# 中文字体配置（必须在sns.set_style之后设置，否则会被覆盖）
sns.set_style("whitegrid")
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
matplotlib.rcParams['font.family'] = 'sans-serif'
matplotlib.rcParams['axes.unicode_minus'] = False

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CSV_DIR = os.path.join(BASE_DIR, "csv")
FIG_DIR = os.path.join(BASE_DIR, "analysis", "figures")
os.makedirs(FIG_DIR, exist_ok=True)

# ============================================
# 数据加载
# ============================================
print("加载数据...")
users = pd.read_csv(os.path.join(CSV_DIR, "users.csv"))
products = pd.read_csv(os.path.join(CSV_DIR, "products.csv"))
behavior = pd.read_csv(os.path.join(CSV_DIR, "user_behavior.csv"))
orders = pd.read_csv(os.path.join(CSV_DIR, "orders.csv"))

behavior["behavior_time"] = pd.to_datetime(behavior["behavior_time"])
orders["order_date"] = pd.to_datetime(orders["order_date"])
users["register_date"] = pd.to_datetime(users["register_date"])

print(f"  用户: {len(users)} | 商品: {len(products)} "
      f"| 行为: {len(behavior)} | 订单: {len(orders)}")

# ============================================
# 图1: DAU与日行为量趋势
# ============================================
print("[1/9] DAU趋势图...")
daily = behavior.groupby(behavior["behavior_time"].dt.date).agg(
    dau=("user_id", "nunique"),
    total=("behavior_id", "count")
).reset_index()
daily["behavior_time"] = pd.to_datetime(daily["behavior_time"])

fig, ax1 = plt.subplots(figsize=(12, 5))
ax1.plot(daily["behavior_time"], daily["dau"], color="#4E79A7", linewidth=1.2, label="DAU")
ax1.set_ylabel("日活跃用户数", color="#4E79A7")
ax1.tick_params(axis="y", labelcolor="#4E79A7")
ax2 = ax1.twinx()
ax2.plot(daily["behavior_time"], daily["total"], color="#E15759",
         linewidth=1, alpha=0.6, label="行为总量")
ax2.set_ylabel("日行为总量", color="#E15759")
ax2.tick_params(axis="y", labelcolor="#E15759")
plt.title("DAU与日行为量趋势（2024.07-2024.12）", fontsize=14, fontweight="bold")
fig.autofmt_xdate()
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "01_dau_trend.png"), dpi=150)
plt.close()

# ============================================
# 图2: 品类销售GMV分布
# ============================================
print("[2/9] 品类GMV分布...")
paid_orders = orders[orders["status"] == "paid"].copy()
paid_orders = paid_orders.merge(products, on="product_id", how="left")
cat_gmv = paid_orders.groupby("category")["amount"].sum().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(cat_gmv.index, cat_gmv.values,
              color=sns.color_palette("Set2", len(cat_gmv)))
for bar, val in zip(bars, cat_gmv.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 500,
            f"{val/10000:.1f}万", ha="center", fontsize=10)
ax.set_ylabel("GMV (元)")
ax.set_title("各品类GMV分布", fontsize=14, fontweight="bold")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "02_category_gmv.png"), dpi=150)
plt.close()

# ============================================
# 图3: 小时级行为热力图
# ============================================
print("[3/9] 小时级行为分布...")
behavior["hour"] = behavior["behavior_time"].dt.hour
behavior["weekday"] = behavior["behavior_time"].dt.dayofweek
hourly = behavior.groupby(["weekday", "hour"]).size().unstack(fill_value=0)
weekday_labels = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

fig, ax = plt.subplots(figsize=(14, 4))
sns.heatmap(hourly, cmap="YlOrRd", ax=ax, yticklabels=weekday_labels,
            cbar_kws={"label": "行为量"})
ax.set_xlabel("小时")
ax.set_ylabel("星期")
ax.set_title("用户行为时间热力图（星期 × 小时）", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "03_hourly_heatmap.png"), dpi=150)
plt.close()

# ============================================
# 图4: RFM用户分层分布
# ============================================
print("[4/9] RFM分层分布...")
rfm_data = paid_orders.groupby("user_id").agg(
    recency=("order_date", lambda x: (pd.Timestamp("2024-12-31") - x.max()).days),
    frequency=("order_id", "count"),
    monetary=("amount", "sum")
).reset_index()

r_score = pd.cut(rfm_data["recency"], bins=[-1, 30, 60, 90, 200],
                 labels=[5, 4, 3, 2]).astype(int)
f_score = pd.qcut(rfm_data["frequency"].rank(method="first"), q=5,
                  labels=[1, 2, 3, 4, 5]).astype(int)
m_score = pd.qcut(rfm_data["monetary"].rank(method="first"), q=5,
                  labels=[1, 2, 3, 4, 5]).astype(int)

def label_segment(r, f, m):
    if r >= 4 and f >= 4 and m >= 4: return "重要价值"
    if r >= 4 and f < 4: return "潜力用户"
    if r < 4 and f >= 4 and m >= 4: return "重要保持"
    if r < 4 and f < 4 and m >= 4: return "重要挽留"
    if r < 3 and f < 3: return "一般挽留"
    return "一般维持"

rfm_data["segment"] = [label_segment(r, f, m) for r, f, m in zip(r_score, f_score, m_score)]
seg_counts = rfm_data["segment"].value_counts()

fig, ax = plt.subplots(figsize=(8, 6))
colors = sns.color_palette("Set3", len(seg_counts))
ax.pie(seg_counts.values, labels=seg_counts.index, autopct="%1.1f%%",
       colors=colors, startangle=90, textprops={"fontsize": 11})
ax.set_title("RFM用户价值分层分布", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "04_rfm_segment.png"), dpi=150)
plt.close()

# ============================================
# 图5: TOP20热销商品
# ============================================
print("[5/9] TOP20热销商品...")
top20 = paid_orders.groupby("product_id").agg(
    sales=("amount", "sum"),
    qty=("quantity", "sum")
).merge(products, on="product_id").sort_values("sales", ascending=False).head(20)

fig, ax = plt.subplots(figsize=(10, 7))
bars = ax.barh(range(len(top20)), top20["sales"],
               color=sns.color_palette("Blues_r", len(top20)))
ax.set_yticks(range(len(top20)))
ax.set_yticklabels([f"{r['category']}-{r['brand']}" for _, r in top20.iterrows()], fontsize=9)
ax.set_xlabel("销售额 (元)")
ax.set_title("TOP20热销商品（按销售额）", fontsize=14, fontweight="bold")
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "05_top20_products.png"), dpi=150)
plt.close()

# ============================================
# 图6: 月度复购率趋势
# ============================================
print("[6/9] 月度复购率...")
orders["month"] = orders["order_date"].dt.to_period("M").astype(str)
monthly_user = orders[orders["status"] == "paid"].groupby(["month", "user_id"]).size().reset_index(name="cnt")
repurchase = monthly_user.groupby("month").agg(
    total_users=("user_id", "count"),
    repeat_users=("cnt", lambda x: (x >= 2).sum())
).reset_index()
repurchase["repeat_rate"] = repurchase["repeat_users"] / repurchase["total_users"] * 100

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(repurchase["month"], repurchase["repeat_rate"],
              color="#59A14F", alpha=0.8, width=0.6)
for bar, val in zip(bars, repurchase["repeat_rate"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f"{val:.1f}%", ha="center", fontsize=10)
ax.set_ylabel("复购率 (%)")
ax.set_title("月度复购率趋势", fontsize=14, fontweight="bold")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "06_repurchase_rate.png"), dpi=150)
plt.close()

# ============================================
# 图7: 用户年龄分布与消费
# ============================================
print("[7/9] 年龄分布与消费...")
user_orders = paid_orders.groupby("user_id").agg(
    total_spend=("amount", "sum"),
    order_cnt=("order_id", "count")
).reset_index()
user_profile = users.merge(user_orders, on="user_id", how="left")
user_profile["age_group"] = pd.cut(user_profile["age"],
    bins=[17, 24, 29, 34, 39, 60],
    labels=["18-24", "25-29", "30-34", "35-39", "40+"])
age_stats = user_profile.groupby("age_group").agg(
    users=("user_id", "count"),
    avg_spend=("total_spend", lambda x: x.mean()),
    total_spend=("total_spend", "sum")
).reset_index()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
ax1.bar(age_stats["age_group"].astype(str), age_stats["users"],
        color=sns.color_palette("Set2", len(age_stats)))
ax1.set_title("用户年龄分布", fontsize=13, fontweight="bold")
ax1.set_ylabel("用户数")

ax2.bar(age_stats["age_group"].astype(str), age_stats["avg_spend"].fillna(0),
        color=sns.color_palette("Set2", len(age_stats)))
ax2.set_title("各年龄段人均消费", fontsize=13, fontweight="bold")
ax2.set_ylabel("人均消费 (元)")
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "07_age_distribution.png"), dpi=150)
plt.close()

# ============================================
# 图8: 城市消费力对比
# ============================================
print("[8/9] 城市消费力...")
city_stats = user_profile.groupby("city").agg(
    users=("user_id", "count"),
    paying_users=("total_spend", lambda x: x.notna().sum()),
    total_spend=("total_spend", "sum")
).reset_index()
city_stats["conversion"] = city_stats["paying_users"] / city_stats["users"] * 100
city_stats = city_stats.sort_values("total_spend", ascending=True)

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(city_stats["city"], city_stats["total_spend"].fillna(0),
               color=sns.color_palette("YlGnBu", len(city_stats)))
for bar, val, conv in zip(bars, city_stats["total_spend"].fillna(0), city_stats["conversion"]):
    ax.text(val + 500, bar.get_y() + bar.get_height()/2,
            f"{val/10000:.1f}万 (转化{conv:.0f}%)", va="center", fontsize=9)
ax.set_xlabel("总消费额 (元)")
ax.set_title("各城市消费总额与转化率", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "08_city_consumption.png"), dpi=150)
plt.close()

# ============================================
# 图9: 用户活跃度分布
# ============================================
print("[9/9] 用户活跃度分布...")
user_activity = behavior.groupby("user_id").agg(
    behavior_cnt=("behavior_id", "count"),
    buy_cnt=("behavior_type", lambda x: (x == "buy").sum())
).reset_index()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# 行为次数分布
ax1.hist(user_activity["behavior_cnt"], bins=50, color="#4E79A7", edgecolor="white", alpha=0.8)
ax1.axvline(user_activity["behavior_cnt"].median(), color="red", linestyle="--",
            label=f"中位数: {user_activity['behavior_cnt'].median():.0f}")
ax1.set_title("用户行为次数分布", fontsize=13, fontweight="bold")
ax1.set_xlabel("行为次数")
ax1.set_ylabel("用户数")
ax1.legend()

# 购买次数分布
buy_dist = user_activity["buy_cnt"].value_counts().sort_index()
ax2.bar(buy_dist.index, buy_dist.values, color="#E15759", alpha=0.8)
ax2.set_title("用户购买次数分布", fontsize=13, fontweight="bold")
ax2.set_xlabel("购买次数")
ax2.set_ylabel("用户数")
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "09_activity_distribution.png"), dpi=150)
plt.close()

# ============================================
print(f"\n所有图表已保存至: {FIG_DIR}")
