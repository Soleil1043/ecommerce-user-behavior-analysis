# 电商平台用户行为分析

以电商平台用户行为数据为载体，完整实践从数据生成、SQL 分析到 Python 可视化的全流程。数据覆盖 2024 年下半年的 5000 名用户、500 个 SKU 和近 4000 笔订单。

## 技术栈

MySQL 8.0 做数据存储和 SQL 分析，Python（Pandas / Matplotlib / Seaborn）负责数据生成和可视化，Excel 做快速验证。三类工具分工协作，构成完整的分析链路。

## 项目结构

```
ecommerce_analysis/
├── sql/
│   ├── ddl.sql                       # 建库建表
│   ├── b01_dau_daily.sql             # 10 道业务 SQL
│   ├── ...
│   └── b10_city_consumption.sql
├── scripts/
│   ├── db_config.py                  # 数据库配置（读环境变量）
│   ├── generate_data.py              # 模拟数据生成
│   └── data_import.py                # 批量导入
├── analysis/
│   ├── eda_analysis.py               # EDA 可视化
│   └── figures/                      # 9 张分析图表
├── csv/                              # 模拟数据（CSV 格式）
├── docs/
│   ├── 分析报告.md                    # 业务分析报告
│   └── 技术设计.md                    # 数据字典 + 问题排查
├── .env                              # 数据库配置（不入库）
└── requirements.txt                  # Python 依赖
```

## 快速开始

```bash
pip install -r requirements.txt

cp .env.example .env
# 编辑 .env，填入 MySQL 密码

python scripts/generate_data.py          # 生成模拟数据
python scripts/data_import.py            # 导入 MySQL
python analysis/eda_analysis.py          # 生成图表

# SQL 查询在 MySQL 客户端中逐个执行 sql/b01-b10_*.sql
```

## 数据源

| 表名 | 记录数 | 说明 |
|------|--------|------|
| users | 5,000 | 注册用户（10 个城市） |
| products | 500 | 商品 SKU（7 个品类） |
| user_behavior | 50,000 | 用户行为（pv/fav/cart/buy） |
| orders | 3,934 | 订单（含已支付/退款/待支付） |

数据由 Python 基于真实电商行业规律（幂律分布、长尾品类、行为转化漏斗比例）模拟生成，用于完整练习端到端分析链路，非来自真实公司交易系统。

## 主要发现

- **二八法则确实成立**。43% 的付费用户贡献了 63% 的 GMV，715 人的消费撑起了平台的收入基本盘。
- **两个品类占据 76% 的 GMV**。电子产品客单价最高（7,646 元），服装订单量最大（728 笔），两者是核心品类。食品客单价最低但复购率最高，是天然的引流工具。
- **拉新质量逐月下滑**。7 月 cohort 的 m1 留存 30.6% 且后续稳定，但 8-10 月 cohort 的 m1 依次降到 24.0%、19.9%、15.5%——可能是渠道变化或用户质量下降所致。
- **晚高峰是下单高峰**。20-23 点贡献了全天最多的浏览和订单量，但周末多出来的活跃主要是"逛"而不是"买"。
- **城市间用户质量均衡**。付费转化率 30%-35% 差异不大，但重庆和成都的 ARPPU 反而高于一线城市。

## 文档

- [分析报告](docs/分析报告.md) — 业务背景、指标体系、核心发现、建议
- [技术设计](docs/技术设计.md) — 数据字典、分析体系设计、问题排查记录

## 许可证

代码：MIT License | 数据：模拟生成，无版权限制
