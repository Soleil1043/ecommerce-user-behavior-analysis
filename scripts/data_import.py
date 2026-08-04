"""
数据导入脚本：将CSV数据批量导入MySQL
"""
import csv
import os
import mysql.connector
from db_config import DB_CONFIG, MYSQL_CONFIG

CSV_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "csv")

TABLE_MAP = {
    "users.csv": {
        "table": "users",
        "columns": ["user_id", "gender", "age", "city", "register_date"],
        "types": ["int", "str", "int", "str", "str"],
    },
    "products.csv": {
        "table": "products",
        "columns": ["product_id", "category", "sub_category", "brand", "price"],
        "types": ["int", "str", "str", "str", "float"],
    },
    "user_behavior.csv": {
        "table": "user_behavior",
        "columns": ["behavior_id", "user_id", "product_id", "behavior_type", "behavior_time"],
        "types": ["int", "int", "int", "str", "str"],
    },
    "orders.csv": {
        "table": "orders",
        "columns": ["order_id", "user_id", "product_id", "quantity",
                     "amount", "order_date", "payment_date", "status"],
        "types": ["int", "int", "int", "int", "float", "str", "str", "str"],
    },
}


def cast_value(value, dtype):
    if value == "" or value is None:
        return None
    if dtype == "int":
        return int(value)
    elif dtype == "float":
        return float(value)
    return value


def import_table(conn, csv_file, config, batch_size=2000):
    cursor = conn.cursor()
    table = config["table"]
    columns = config["columns"]
    types = config["types"]

    cursor.execute(f"DELETE FROM {table}")

    csv_path = os.path.join(CSV_DIR, csv_file)
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)

        placeholders = ", ".join(["%s"] * len(columns))
        col_str = ", ".join(columns)
        sql = f"INSERT INTO {table} ({col_str}) VALUES ({placeholders})"

        batch = []
        total = 0
        for row in reader:
            values = [cast_value(v, t) for v, t in zip(row, types)]
            batch.append(values)
            if len(batch) >= batch_size:
                cursor.executemany(sql, batch)
                conn.commit()
                total += len(batch)
                batch = []

        if batch:
            cursor.executemany(sql, batch)
            conn.commit()
            total += len(batch)

    cursor.close()
    print(f"  {table}: {total} 行导入完成")


def main():
    print("=== 数据导入MySQL ===")

    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor()

    cursor.execute("CREATE DATABASE IF NOT EXISTS ecommerce_analysis "
                   "DEFAULT CHARACTER SET utf8mb4")
    cursor.close()

    conn.database = DB_CONFIG["database"]
    print(f"已连接数据库: {DB_CONFIG['database']}")

    ddl_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sql", "ddl.sql")
    with open(ddl_path, "r", encoding="utf-8") as f:
        ddl_sql = f.read()
    for stmt in ddl_sql.split(";"):
        stmt = stmt.strip()
        if stmt and not stmt.startswith("--") and not stmt.startswith("CREATE DATABASE"):
            try:
                conn.cmd_query(stmt + ";")
            except Exception:
                pass
    print("DDL执行完成")

    for csv_file, config in TABLE_MAP.items():
        import_table(conn, csv_file, config)

    conn.close()
    print("\n所有数据导入完成!")


if __name__ == "__main__":
    main()
