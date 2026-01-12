from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_FILE = 'database.db'

def get_db_connection():
    if not os.path.exists(DB_FILE):
        return None
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/')
def home():
    return jsonify({
        'message': 'Vulnerable SQL Injection Demo App',
        'warning': 'This app is intentionally vulnerable for educational purposes',
        'endpoints': {
            'POST /login': {
                'description': 'User authentication (Vulnerable to auth bypass)',
                'body': {
                    'username': 'string',
                    'password': 'string'
                },
                'example': {
                    'username': 'alice',
                    'password': 'alice456'
                },
                'vulnerability': 'String formatting allows SQL injection in username/password fields'
            },
            'GET /search': {
                'description': 'Search products by name (Vulnerable to UNION injection)',
                'params': {
                    'q': 'search term'
                },
                'example': '/search?q=Laptop',
                'vulnerability': 'Unescaped LIKE clause allows UNION-based data extraction'
            },
            'GET /user': {
                'description': 'Get user by ID (Vulnerable to boolean/error injection)',
                'params': {
                    'id': 'user ID'
                },
                'example': '/user?id=1',
                'vulnerability': 'Direct input insertion allows boolean logic and OR conditions'
            }
        }
    })


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database not initialized. Run init_db.py first.'}), 500
    
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    print(f"[QUERY]: {query}")
    
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'role': user['role']
                },
                'executed_query': query
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Invalid credentials',
                'executed_query': query
            }), 401
            
    except sqlite3.Error as e:
        conn.close()
        return jsonify({
            'error': f'Database error: {str(e)}',
            'executed_query': query
        }), 500


@app.route('/search')
def search():
    search_term = request.args.get('q', '')
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database not initialized. Run init_db.py first.'}), 500
    
    query = f"SELECT * FROM products WHERE name LIKE '%{search_term}%'"
    print(f"[QUERY]: {query}")
    
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        
        products = [dict(row) for row in results]
        
        return jsonify({
            'success': True,
            'search_term': search_term,
            'results': products,
            'count': len(products),
            'executed_query': query
        })
        
    except sqlite3.Error as e:
        conn.close()
        return jsonify({
            'error': f'Database error: {str(e)}',
            'executed_query': query
        }), 500


@app.route('/user')
def user():
    user_id = request.args.get('id', '')
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database not initialized. Run init_db.py first.'}), 500
    
    query = f"SELECT * FROM users WHERE id = {user_id}"
    print(f"[QUERY]: {query}")
    
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        
        if results:
            users = [dict(row) for row in results]
            return jsonify({
                'success': True,
                'users': users,
                'count': len(users),
                'executed_query': query
            })
        else:
            return jsonify({
                'success': False,
                'message': 'User not found',
                'executed_query': query
            }), 404
            
    except sqlite3.Error as e:
        conn.close()
        return jsonify({
            'error': f'Database error: {str(e)}',
            'executed_query': query
        }), 500


if __name__ == '__main__':
    if not os.path.exists(DB_FILE):
        print("ERROR: Database not found!")
        print("Please run 'python init_db.py' first to create the database.")
        exit(1)
    
    print("Vulnerable SQL Injection Demo App")
    print("Starting server on http://localhost:5000")
    print("Press CTRL+C to stop")
    
    app.run(debug=True, port=5000)
