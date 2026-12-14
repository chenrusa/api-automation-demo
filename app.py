from flask import Flask, request, jsonify
import sqlite3, uuid

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('test.db')
    conn.execute('CREATE TABLE IF NOT EXISTS orders (id TEXT, user_id TEXT, amount REAL, status TEXT)')
    conn.commit()
    conn.close()

init_db()

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    if data.get('username') == 'test' and data.get('password') == '123456':
        return jsonify({'token': 'fake-token-abc'}), 200
    return jsonify({'error': 'unauthorized'}), 401


@app.route('/orders', methods=['POST'])
def create_order():
    if request.headers.get('Authorization') != 'Bearer fake-token-abc':
        return jsonify({'error': 'unauthorized'}), 401

    data = request.json
    amount = data.get('amount')

    # 【新增这部分校验逻辑】
    if amount is None:
        return jsonify({'error': 'amount required'}), 400
    # 判断是不是数字，并且要大于 0
    if not isinstance(amount, (int, float)) or amount <= 0:
        return jsonify({'error': 'amount must be a positive number'}), 400

    order_id = str(uuid.uuid4())
    conn = sqlite3.connect('test.db')
    conn.execute('INSERT INTO orders VALUES (?, ?, ?, ?)', (order_id, 'test', amount, 'created'))
    conn.commit()
    conn.close()
    return jsonify({'id': order_id, 'status': 'created'}), 201

@app.route('/orders/<order_id>', methods=['GET'])
def get_order(order_id):
    if request.headers.get('Authorization') != 'Bearer fake-token-abc':
        return jsonify({'error': 'unauthorized'}), 401
    conn = sqlite3.connect('test.db')
    row = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    conn.close()
    if row:
        return jsonify({'id': row[0], 'amount': row[2], 'status': row[3]}), 200
    return jsonify({'error': 'not found'}), 404


@app.route('/orders', methods=['GET'])
def get_orders():
    if request.headers.get('Authorization') != 'Bearer fake-token-abc':
        return jsonify({'error': 'unauthorized'}), 401

    conn = sqlite3.connect('test.db')
    rows = conn.execute('SELECT * FROM orders').fetchall()
    conn.close()

    orders = [{'id': row[0], 'amount': row[2], 'status': row[3]} for row in rows]
    return jsonify({'orders': orders}), 200


# 1. 查订单列表的接口（支持分页）
@app.route('/orders/list', methods=['GET'])
def get_orders_list():
    if request.headers.get('Authorization') != 'Bearer fake-token-abc':
        return jsonify({'error': 'unauthorized'}), 401

    # 【修改这里】先拿到原始字符串，自己做判断
    page_str = request.args.get('page', '1')
    size_str = request.args.get('size', '10')

    if not page_str.isdigit() or not size_str.isdigit():
        return jsonify({'error': 'page and size must be numbers'}), 400

    page = int(page_str)
    size = int(size_str)

    conn = sqlite3.connect('test.db')
    offset = (page - 1) * size
    rows = conn.execute('SELECT * FROM orders LIMIT ? OFFSET ?', (size, offset)).fetchall()
    conn.close()

    orders = [{'id': row[0], 'amount': row[2], 'status': row[3]} for row in rows]
    return jsonify({'page': page, 'size': size, 'data': orders}), 200


# 2. 取消订单的接口
@app.route('/orders/<order_id>', methods=['DELETE'])
def delete_order(order_id):
    if request.headers.get('Authorization') != 'Bearer fake-token-abc':
        return jsonify({'error': 'unauthorized'}), 401

    conn = sqlite3.connect('test.db')
    # 先查一下有没有这个订单
    row = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'order not found'}), 404

    # 更新状态为 cancelled
    conn.execute('UPDATE orders SET status = ? WHERE id = ?', ('cancelled', order_id))
    conn.commit()
    conn.close()

    return jsonify({'message': 'order cancelled'}), 200

if __name__ == '__main__':
    app.run(port=5000)