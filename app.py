from flask import Flask, render_template, request, redirect, url_for, session
import psycopg2

app = Flask(__name__)
app.secret_key = 'projeto_secreto_multi_contas'

def get_db_connection():
    try:
        return psycopg2.connect(
            host="localhost",
            database="sistema_local",
            user="postgres",
            password="1234",
            client_encoding='latin1'
        )
    except Exception as e:
        print(f"Erro na conexão: {e}")
        return None

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome, email, senha = request.form['nome'], request.form['email'], request.form['senha']
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Verifica se já existe
        cur.execute('SELECT id FROM usuarios WHERE email = %s', (email,))
        if cur.fetchone():
            cur.close()
            conn.close()
            return render_template('cadastro.html', erro_cadastro="Este e-mail já existe!")
        
        cur.execute('INSERT INTO usuarios (nome, email, senha) VALUES (%s, %s, %s)', (nome, email, senha))
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('login'))
    return render_template('cadastro.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email, senha = request.form['email'], request.form['senha']
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT * FROM usuarios WHERE email = %s AND senha = %s', (email, senha))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user:
            session['nome'] = user[1]
            session['id'] = user[0]
            return redirect(url_for('dashboard'))
        return render_template('login.html', erro="Login inválido.")
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'nome' in session:
        return render_template('dashboard.html', nome=session['nome'])
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/excluir')
def excluir():
    if 'id' in session:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('DELETE FROM usuarios WHERE id = %s', (session['id'],))
        conn.commit()
        cur.close()
        conn.close()
        session.clear()
    return redirect(url_for('cadastro'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)