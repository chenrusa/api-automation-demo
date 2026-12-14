import sqlite3


def query_order_status(order_id):
    """去数据库里查订单状态"""
    conn = sqlite3.connect('test.db')
    # 执行 SQL 查询
    row = conn.execute('SELECT status FROM orders WHERE id = ?', (order_id,)).fetchone()
    conn.close()

    # 如果查到了，返回状态；如果没查到，返回 None
    if row:
        return row[0]
    return None