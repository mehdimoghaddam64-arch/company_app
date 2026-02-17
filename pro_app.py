from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_PATH = 'pro_v5.db'

# ================= Utility Functions =================

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_company(id):
    conn = get_db_connection()
    company = conn.execute('SELECT * FROM companies WHERE id = ?', (id,)).fetchone()
    conn.close()
    return company

def search_companies(query):
    conn = get_db_connection()
    query_like = f"%{query}%"
    results = conn.execute(
        '''SELECT * FROM companies 
           WHERE name LIKE ? OR manager LIKE ?''', 
        (query_like, query_like)
    ).fetchall()
    conn.close()
    return results

# ================= Routes =================

@app.route('/')
def index():
    q = request.args.get('q','')
    if q:
        companies = search_companies(q)
    else:
        conn = get_db_connection()
        companies = conn.execute('SELECT * FROM companies').fetchall()
        conn.close()
    return render_template('index.html', companies=companies, query=q)

@app.route('/add', methods=['GET','POST'])
def add():
    if request.method == 'POST':
        name = request.form['name']
        manager = request.form['manager']
        manager_expiry = request.form['manager_expiry']
        board_expiry = request.form['board_expiry']
        shareholders = request.form['shareholders']
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO companies (name, manager, manager_expiry, board_expiry, shareholders)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, manager, manager_expiry, board_expiry, shareholders))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('form.html', company={}, action='/add')

@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit(id):
    company = get_company(id)
    if not company:
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form['name']
        manager = request.form['manager']
        manager_expiry = request.form['manager_expiry']
        board_expiry = request.form['board_expiry']
        shareholders = request.form['shareholders']
        conn = get_db_connection()
        conn.execute('''
            UPDATE companies 
            SET name=?, manager=?, manager_expiry=?, board_expiry=?, shareholders=?
            WHERE id=?
        ''', (name, manager, manager_expiry, board_expiry, shareholders, id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    return render_template('form.html', company=company, action=f'/edit/{id}')

@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM companies WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# ================= Run =================
if __name__ == '__main__':
    app.run(debug=True)
