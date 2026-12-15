from flask import Flask, request, jsonify
import mysql.connector
import os
import yaml

app = Flask(__name__)

# MySQL configuration from environment variables
db_config = yaml.safe_load(open('db_config.yaml'))
app.config['MYSQL_HOST'] = db_config['mysql']['host']
app.config['MYSQL_USER'] = db_config['mysql']['user']
app.config['MYSQL_PASSWORD'] = db_config['mysql']['password']
app.config['MYSQL_DB'] = db_config['mysql']['database']
app.config['MYSQL_PORT'] = db_config['mysql']['port']

def get_db():
    """Get database connection"""
    return mysql.connector.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD'],
        database=app.config['MYSQL_DB'],
        port=app.config['MYSQL_PORT']
    )


# --- READ Operations ---

@app.route('/api/employees', methods=['GET'])
def get_employees():
    """Get all employees"""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id, first_name, last_name, email, phone, department, position, salary, hire_date FROM employees')
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({'employees': result})


@app.route('/api/employees/<int:employee_id>', methods=['GET'])
def get_employee(employee_id):
    """Get a single employee by ID"""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id, first_name, last_name, email, phone, department, position, salary, hire_date FROM employees WHERE id = %s', (employee_id,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    if not result:
        return jsonify({'error': 'Employee not found'}), 404
    return jsonify(result)


# --- CREATE Operations ---

@app.route('/api/employees', methods=['POST'])
def create_employee():
    """Create a new employee"""
    data = request.get_json()
    required_fields = ['first_name', 'last_name', 'email']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO employees (first_name, last_name, email, phone, department, position, salary) VALUES (%s, %s, %s, %s, %s, %s, %s)',
        (data['first_name'], data['last_name'], data['email'],
         data.get('phone'), data.get('department'), data.get('position'), data.get('salary'))
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()

    return jsonify({'message': 'Employee created successfully', 'id': new_id}), 201


# --- UPDATE Operations ---

@app.route('/api/employees/<int:employee_id>', methods=['PUT'])
def update_employee(employee_id):
    """Update an existing employee"""
    data = request.get_json()
    conn = get_db()
    cursor = conn.cursor()

    # Check if employee exists
    cursor.execute('SELECT id FROM employees WHERE id = %s', (employee_id,))
    if cursor.fetchone() is None:
        cursor.close()
        conn.close()
        return jsonify({'error': 'Employee not found'}), 404

    # Build dynamic update query
    update_fields = []
    values = []

    if 'first_name' in data:
        update_fields.append('first_name = %s')
        values.append(data['first_name'])
    if 'last_name' in data:
        update_fields.append('last_name = %s')
        values.append(data['last_name'])
    if 'email' in data:
        update_fields.append('email = %s')
        values.append(data['email'])
    if 'phone' in data:
        update_fields.append('phone = %s')
        values.append(data['phone'])
    if 'department' in data:
        update_fields.append('department = %s')
        values.append(data['department'])
    if 'position' in data:
        update_fields.append('position = %s')
        values.append(data['position'])
    if 'salary' in data:
        update_fields.append('salary = %s')
        values.append(data['salary'])

    if not update_fields:
        cursor.close()
        conn.close()
        return jsonify({'error': 'No fields to update'}), 400

    values.append(employee_id)
    query = f'UPDATE employees SET {", ".join(update_fields)} WHERE id = %s'
    cursor.execute(query, tuple(values))
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({'message': 'Employee updated successfully'})


# --- DELETE Operations ---

@app.route('/api/employees/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):
    """Delete an employee"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM employees WHERE id = %s', (employee_id,))
    conn.commit()
    rows_affected = cursor.rowcount
    cursor.close()
    conn.close()

    if rows_affected == 0:
        return jsonify({'error': 'Employee not found'}), 404

    return jsonify({'message': 'Employee deleted successfully'})


# --- Health Check ---

@app.route('/health', methods=['GET'])
def health_check():
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        conn.close()
        return jsonify({'status': 'healthy', 'database': 'connected'})
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)