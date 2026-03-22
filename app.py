from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# --- Database Configuration ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- Data Model ---
class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    # 0 = Pending, 1 = Completed
    status = db.Column(db.Integer, default=0) 
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Task {self.id}>'

# rute

@app.route('/', methods=['POST', 'GET'])
def index():
    if request.method == 'POST':
        user_input = request.form['content']
        new_entry = Todo(content=user_input)

        try:
            db.session.add(new_entry)
            db.session.commit()
            return redirect('/')
        except:
            return 'Error: Could not add your task to the database.'

    else:
        # atur dta men
        all_tasks = Todo.query.order_by(Todo.date_created.desc()).all()
        return render_template('index.html', tasks=all_tasks)

@app.route('/delete/<int:id>')
def delete(id):
    task_to_remove = Todo.query.get_or_404(id)

    try:
        db.session.delete(task_to_remove)
        db.session.commit()
        return redirect('/')
    except:
        return 'Error: Could not delete that task.'

@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    target_task = Todo.query.get_or_404(id)

    if request.method == 'POST':
        target_task.content = request.form['content']

        try:
            db.session.commit()
            return redirect('/')
        except:
            return 'Error: Could not update the task.'

    else:
        return render_template('update.html', task=target_task)

@app.route('/done/<int:id>')
def done(id):
    task = Todo.query.get_or_404(id)

    try:
        # Toggle Logic: Switch between 0 and 1
        if task.status == 0:
            task.status = 1
        else:
            task.status = 0
            
        db.session.commit()
        return redirect('/')
    except:
        return 'Error: Could not update task status.'

# --- App Initialization ---
if __name__ == "__main__":
    # Create the database file if it doesn't exist
    with app.app_context():
        db.create_all()
    app.run(debug=True)