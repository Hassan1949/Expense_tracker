from flask import Flask, render_template, request, redirect, url_for
import csv
import os
from datetime import datetime, timedelta

app = Flask(__name__)
DATA_FILE = 'expenses.csv'

# 1. Initialize CSV file
def initialize_csv():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'amount', 'category', 'date', 'description'])

# 2. Read data from CSV
def read_data():
    expenses = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            expenses = list(csv.DictReader(f))
    return expenses

# 3. Write data to CSV
def write_to_csv(expenses):
    with open(DATA_FILE, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'amount', 'category', 'date', 'description'])
        for e in expenses:
            writer.writerow([e['id'], e['amount'], e['category'], e['date'], e['description']])

# --- ROUTES ---

@app.route('/')
def welcome():
    return render_template('welcome.html')

@app.route('/dashboard')
def index():
    expenses = read_data()
    total = sum(float(e['amount']) for e in expenses)
    
    today = datetime.now()
    current_date = today.strftime("%A, %d %B %Y") 
    
    last_week = today - timedelta(days=7)
    last_month = today - timedelta(days=30)
    
    weekly_total = 0
    monthly_total = 0
    
    for e in expenses:
        try:
            expense_date = datetime.strptime(e['date'], '%Y-%m-%d')
            amount = float(e['amount'])
            if expense_date >= last_week:
                weekly_total += amount
            if expense_date >= last_month:
                monthly_total += amount
        except:
            continue

    labels = list(set(e['category'] for e in expenses))
    values = [sum(float(e['amount']) for e in expenses if e['category'] == c) for c in labels]

    return render_template('index.html', 
                           expenses=expenses, 
                           total=total, 
                           weekly_total=weekly_total, 
                           monthly_total=monthly_total,
                           chart_labels=labels, 
                           chart_values=values,
                           current_date=current_date)

@app.route('/add', methods=['POST'])
def add():
    expenses = read_data()
    new_id = str(int(expenses[-1]['id']) + 1) if expenses else "1"
    row = [new_id, request.form['amount'], request.form['category'], request.form['date'], request.form['description']]
    with open(DATA_FILE, 'a', newline='') as f:
        csv.writer(f).writerow(row)
    return redirect(url_for('index'))

@app.route('/delete/<id>')
def delete(id):
    expenses = [e for e in read_data() if e['id'] != id]
    write_to_csv(expenses)
    return redirect(url_for('index'))

@app.route('/edit_page/<id>')
def edit_page(id):
    expenses = read_data()
    expense = next((e for e in expenses if e['id'] == id), None)
    return render_template('edit.html', expense=expense)

@app.route('/update/<id>', methods=['POST'])
def update(id):
    expenses = read_data()
    for e in expenses:
        if e['id'] == id:
            e['amount'] = request.form['amount']
            e['category'] = request.form['category']
            e['date'] = request.form['date']
            e['description'] = request.form['description']
    write_to_csv(expenses)
    return redirect(url_for('index'))

@app.route('/history')
def history():
    expenses = read_data()
    expenses.reverse() 
    current_date = datetime.now().strftime("%A, %d %B %Y")
    return render_template('history.html', expenses=expenses, current_date=current_date)

# --- SETTINGS & DELETE ALL ---

@app.route('/settings')
def settings():
    current_date = datetime.now().strftime("%A, %d %B %Y")
    return render_template('settings.html', current_date=current_date)

@app.route('/delete_all', methods=['POST'])
def delete_all():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, mode='w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=['id', 'amount', 'category', 'date', 'description'])
            writer.writeheader()
    return redirect(url_for('index'))

if __name__ == '__main__':
    initialize_csv()
    app.run(debug=True)