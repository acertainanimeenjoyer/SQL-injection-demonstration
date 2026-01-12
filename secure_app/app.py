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
        'message': 'Secure SQL Injection Demo App',
        'info': 'This app uses parameterized queries to prevent SQL injection',
        'endpoints': {
            'POST /login': {
                'description': 'User authentication (Secured with parameterized queries)',
                'body': {
                    'username': 'string',
                    'password': 'string'
                },
                'example': {
                    'username': 'alice',
                    'password': 'alice456'
                },
                'security': 'Uses placeholders (?) to safely pass user input'
            },
            'GET /search': {
                'description': 'Search products by name (Secured against UNION injection)',
                'params': {
                    'q': 'search term'
                },
                'example': '/search?q=Laptop',
                'security': 'LIKE pattern built in Python, passed as parameter'
            },
            'GET /user': {
                'description': 'Get user by ID (Secured with validation + parameterization)',
                'params': {
                    'id': 'user ID (integer)'
                },
                'example': '/user?id=1',
                'security': 'Input type validation + parameterized query'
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
    
    query = "SELECT * FROM users WHERE username = ? AND password = ?"
    params = (username, password)
    print(f"[QUERY]: {query}")
    print(f"[PARAMETERS]: {params}")
    
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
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
                }
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Invalid credentials'
            }), 401
            
    except sqlite3.Error as e:
        conn.close()
        print(f"[ERROR]: {str(e)}")
        return jsonify({'error': 'An error occurred during login'}), 500


@app.route('/search')
def search():
    search_term = request.args.get('q', '')
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database not initialized. Run init_db.py first.'}), 500
    
    like_pattern = f'%{search_term}%'
    query = "SELECT * FROM products WHERE name LIKE ?"
    params = (like_pattern,)
    print(f"[QUERY]: {query}")
    print(f"[PARAMETERS]: {params}")
    
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        products = [dict(row) for row in results]
        
        return jsonify({
            'success': True,
            'search_term': search_term,
            'results': products,
            'count': len(products)
        })
        
    except sqlite3.Error as e:
        conn.close()
        print(f"[ERROR]: {str(e)}")
        return jsonify({'error': 'An error occurred during search'}), 500


@app.route('/user')
def user():
    user_id_str = request.args.get('id', '')
    
    try:
        user_id = int(user_id_str)
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid user ID format. Must be an integer.', 'received': user_id_str}), 400
    
    if user_id < 1:
        return jsonify({'error': 'User ID must be a positive integer', 'received': user_id}), 400
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database not initialized. Run init_db.py first.'}), 500
    
    query = "SELECT * FROM users WHERE id = ?"
    params = (user_id,)
    print(f"[QUERY]: {query}")
    print(f"[PARAMETERS]: {params}")
    
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        if results:
            users = [dict(row) for row in results]
            return jsonify({
                'success': True,
                'users': users,
                'count': len(users)
            })
        else:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
            
    except sqlite3.Error as e:
        conn.close()
        print(f"[ERROR]: {str(e)}")
        return jsonify({
            'error': 'An error occurred during user lookup'
        }), 500


if __name__ == '__main__':
    if not os.path.exists(DB_FILE):
        print("ERROR: Database not found!")
        print("Please run 'python init_db.py' first to create the database.")
        exit(1)
    
    print("Secure SQL Injection Demo App")
    print("Starting server on http://localhost:5001")
    print("Press CTRL+C to stop")
    
    app.run(debug=True, port=5001)
