"""
电商平台模拟数据生成脚本
生成4张表：users, products, user_behavior, orders
数据量：5000用户 / 500商品 / ~50000行为记录 / ~8000订单
"""
import random
import csv
import os
from datetime import datetime, timedelta

random.seed(42)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "csv")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================
# 1. 用户表 (5000条)
# ============================================
CITIES = ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "南京", "西安", "重庆"]
CITY_WEIGHTS = [15, 15, 12, 12, 10, 8, 8, 8, 6, 6]

def generate_users(n=5000):
    users = []
    for i in range(1, n + 1):
        gender = random.choices(["M", "F"], weights=[55, 45])[0]
        age = max(18, min(55, int(random.gauss(29, 8))))
        city = random.choices(CITIES, weights=CITY_WEIGHTS)[0]
        register_date = datetime(2024, 1, 1) + timedelta(
            days=random.randint(0, 181)
        )
        users.append({
            "user_id": i,
            "gender": gender,
            "age": age,
            "city": city,
            "register_date": register_date.strftime("%Y-%m-%d"),
        })
    return users

# ============================================
# 2. 商品表 (500条)
# ============================================
CATEGORY_MAP = {
    "electronics": {
        "subs": ["手机", "笔记本", "平板", "耳机", "智能手表", "相机"],
        "brands": ["华为", "小米", "OPPO", "荣耀", "联想", "索尼", "三星"],
        "price_range": (99, 8999),
    },
    "clothing": {
        "subs": ["衬衫", "裤装", "连衣裙", "外套", "运动鞋", "配饰"],
        "brands": ["优衣库", "ZARA", "李宁", "安踏", "波司登", "GXG"],
        "price_range": (49, 1999),
    },
    "food": {
        "subs": ["零食", "饮料", "茶叶", "咖啡", "干货"],
        "brands": ["三只松鼠", "良品铺子", "百草味", "元气森林", "雀巢"],
        "price_range": (9, 299),
    },
    "home": {
        "subs": ["床上用品", "厨具", "家具", "装饰", "收纳"],
        "brands": ["宜家", "罗莱", "苏泊尔", "美的", "全友"],
        "price_range": (29, 2999),
    },
    "beauty": {
        "subs": ["护肤", "彩妆", "香水", "护发"],
        "brands": ["欧莱雅", "兰蔻", "雅诗兰黛", "百雀羚", "完美日记"],
        "price_range": (39, 899),
    },
    "sports": {
        "subs": ["健身器材", "户外装备", "骑行", "球类"],
        "brands": ["李宁", "安踏", "迪卡侬", "耐克", "阿迪达斯"],
        "price_range": (59, 3999),
    },
    "books": {
        "subs": ["小说", "社科", "教材", "漫画"],
        "brands": ["中信出版社", "机械工业", "人民文学", "科学出版社"],
        "price_range": (15, 199),
    },
}

# 各品类商品数量配比
CATEGORY_COUNTS = {
    "electronics": 90,
    "clothing": 85,
    "food": 70,
    "home": 65,
    "beauty": 70,
    "sports": 60,
    "books": 60,
}

def generate_products():
    products = []
    pid = 1
    for cat, count in CATEGORY_COUNTS.items():
        info = CATEGORY_MAP[cat]
        for _ in range(count):
            sub = random.choice(info["subs"])
            brand = random.choice(info["brands"])
            lo, hi = info["price_range"]
            price = round(random.uniform(lo, hi), 2)
            products.append({
                "product_id": pid,
                "category": cat,
                "sub_category": sub,
                "brand": brand,
                "price": price,
            })
            pid += 1
    return products

# ============================================
# 3. 用户行为表 (~50000条)
# ============================================

# 商品品类热度权重（electronics和clothing更热门）
def get_category_weight(category):
    weights = {
        "electronics": 20,
        "clothing": 18,
        "food": 15,
        "beauty": 14,
        "home": 10,
        "sports": 12,
        "books": 11,
    }
    return weights.get(category, 1)

def generate_behaviors(users, products, target=50000):
    behaviors = []
    bid = 1

    # 按品类热度给商品加权
    product_pool = []
    for p in products:
        w = get_category_weight(p["category"])
        product_pool.extend([p["product_id"]] * w)

    # 构建品类->商品ID映射
    cat_to_products = {}
    for p in products:
        cat_to_products.setdefault(p["category"], []).append(p["product_id"])

    # 用户活跃度：幂律分布
    user_activity = {}
    for u in users:
        uid = u["user_id"]
        if random.random() < 0.15:
            # 15%高活跃用户
            user_activity[uid] = random.randint(20, 80)
        elif random.random() < 0.5:
            # 中等活跃
            user_activity[uid] = random.randint(5, 19)
        else:
            # 低活跃
            user_activity[uid] = random.randint(1, 4)

    start = datetime(2024, 7, 1)
    end = datetime(2024, 12, 31, 23, 59)
    total_seconds = int((end - start).total_seconds())

    for uid, count in user_activity.items():
        for _ in range(count):
            if bid > target:
                break
            pid = random.choice(product_pool)

            # 行为类型分布：pv 78%, cart 7%, fav 5%, buy 10%
            r = random.random()
            if r < 0.78:
                btype = "pv"
            elif r < 0.85:
                btype = "fav"
            elif r < 0.92:
                btype = "cart"
            else:
                btype = "buy"

            # 时间分布：白天偏多，晚间高峰
            btime = start + timedelta(seconds=random.randint(0, total_seconds))
            hour = btime.hour
            # 如果在凌晨低峰时段，有一定概率推到白天
            if hour < 7 and random.random() < 0.7:
                btime = btime.replace(hour=random.randint(9, 22))

            behaviors.append({
                "behavior_id": bid,
                "user_id": uid,
                "product_id": pid,
                "behavior_type": btype,
                "behavior_time": btime.strftime("%Y-%m-%d %H:%M:%S"),
            })
            bid += 1

    return behaviors

# ============================================
# 4. 订单表 (~8000条)
# ============================================

def generate_orders(behaviors, products):
    product_price = {p["product_id"]: p["price"] for p in products}

    orders = []
    oid = 1
    buy_behaviors = [b for b in behaviors if b["behavior_type"] == "buy"]

    for b in buy_behaviors:
        pid = b["product_id"]
        price = product_price[pid]
        quantity = random.choices([1, 2, 3, 4, 5], weights=[60, 20, 10, 6, 4])[0]

        # 85%原价，15%打8-9折
        if random.random() < 0.15:
            discount = random.uniform(0.8, 0.9)
        else:
            discount = 1.0
        amount = round(float(price) * quantity * discount, 2)

        btime = datetime.strptime(b["behavior_time"], "%Y-%m-%d %H:%M:%S")
        order_date = btime.date()

        # 支付时间：90%当天，10%次日
        if random.random() < 0.9:
            payment_date = order_date
        else:
            payment_date = order_date + timedelta(days=1)

        # 订单状态：90%已支付，5%退款，5%待支付
        r = random.random()
        if r < 0.90:
            status = "paid"
            payment_date = payment_date
        elif r < 0.95:
            status = "refunded"
        else:
            status = "pending"
            payment_date = None

        orders.append({
            "order_id": oid,
            "user_id": b["user_id"],
            "product_id": pid,
            "quantity": quantity,
            "amount": amount,
            "order_date": order_date.strftime("%Y-%m-%d"),
            "payment_date": payment_date.strftime("%Y-%m-%d") if payment_date else "",
            "status": status,
        })
        oid += 1

    return orders

# ============================================
# 生成并写入CSV
# ============================================

def write_csv(data, filename, fieldnames):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"  {filename}: {len(data)} 行")

def main():
    print("=== 电商平台模拟数据生成 ===")

    print("[1/4] 生成用户数据...")
    users = generate_users()
    write_csv(users, "users.csv",
              ["user_id", "gender", "age", "city", "register_date"])

    print("[2/4] 生成商品数据...")
    products = generate_products()
    write_csv(products, "products.csv",
              ["product_id", "category", "sub_category", "brand", "price"])

    print("[3/4] 生成用户行为数据...")
    behaviors = generate_behaviors(users, products)
    write_csv(behaviors, "user_behavior.csv",
              ["behavior_id", "user_id", "product_id", "behavior_type", "behavior_time"])

    print("[4/4] 生成订单数据...")
    orders = generate_orders(behaviors, products)
    write_csv(orders, "orders.csv",
              ["order_id", "user_id", "product_id", "quantity",
               "amount", "order_date", "payment_date", "status"])

    print(f"\n数据生成完成，文件保存在: {OUTPUT_DIR}")
    print(f"  用户: {len(users)} | 商品: {len(products)} "
          f"| 行为: {len(behaviors)} | 订单: {len(orders)}")

if __name__ == "__main__":
    main()
