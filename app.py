from flask import Flask, render_template, request, jsonify
from config import Config
from models import Task

app = Flask(__name__)
app.config.from_object(Config)

@app.route('/')
def index():
    """Home page"""
    tasks = Task.get_all()
    return render_template('index.html', tasks=tasks)

@app.route('/api/tasks', methods=['GET'])
def api_get_tasks():
    """Get all tasks"""
    tasks = Task.get_all()
    return jsonify(tasks)

@app.route('/api/tasks', methods=['POST'])
def api_create_task():
    """Create new task"""
    data = request.get_json()
    if not data or 'title' not in data:
        return jsonify({'error': 'Title required'}), 400
    
    task = Task.create(data['title'], data.get('description', ''))
    if task:
        return jsonify(task), 201
    return jsonify({'error': 'Failed to create task'}), 500

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def api_update_task(task_id):
    """Update task"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    task = Task.update(task_id, **data)
    if task:
        return jsonify(task)
    return jsonify({'error': 'Task not found'}), 404

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def api_delete_task(task_id):
    """Delete task"""
    if Task.delete(task_id):
        return jsonify({'message': 'Task deleted'})
    return jsonify({'error': 'Task not found'}), 404

if __name__ == '__main__':
    Task.init_db()
    app.run(debug=True)
