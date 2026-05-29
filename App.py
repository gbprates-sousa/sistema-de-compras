import secrets
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Cliente, Produto, Carrinho
from forms import LoginForm, RegisterForm, AdminLoginForm, ForgotPasswordForm, ResetPasswordForm
import requests


app = Flask(__name__)
app.config['SECRET_KEY'] = 'sua_chave_secreta'
app.config["SQLALCHEMY_DATABASE_URI"] = '{SGBD}://{usuario}:{senha}@{servidor}/{database}'.format(
        SGBD = 'mysql+mysqlconnector',
        usuario = 'root',
        senha = 'sua_nova_senha_aqui',
        servidor = 'localhost',
        database = 'mercado')
db.init_app(app)

@app.route('/')
def index():
    return redirect(url_for('home'))

@app.route('/home')
def home():
    if 'cliente_id' in session:
        return redirect(url_for('lista_produtos'))
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data, method='pbkdf2:sha256')
        new_cliente = Cliente(nome=form.nome.data, email=form.email.data, senha=hashed_password)
        db.session.add(new_cliente)
        db.session.commit()
        flash('Registro bem-sucedido! Faça login para continuar.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        cliente = Cliente.query.filter_by(email=form.email.data).first()
        if cliente and check_password_hash(cliente.senha, form.password.data):
            session['cliente_id'] = cliente.id
            return redirect(url_for('lista_produtos'))
        else:
            flash('Login falhou. Verifique seu e-mail e senha.', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
def logout():
    session.pop('cliente_id', None)
    return redirect(url_for('home'))

@app.route('/produtos')
def lista_produtos():
    produtos = Produto.query.all()
    return render_template('lista_produtos.html', produtos=produtos)

@app.route('/add_to_cart/<int:produto_id>')
def add_to_cart(produto_id):
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    produto = Produto.query.get_or_404(produto_id)
    carrinho_item = Carrinho(cliente_id=session['cliente_id'], produto_id=produto.id)
    db.session.add(carrinho_item)
    db.session.commit()
    flash('Produto adicionado ao carrinho!', 'success')
    return redirect(url_for('lista_produtos'))

@app.route('/carrinho')
def carrinho():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    carrinho_items = Carrinho.query.filter_by(cliente_id=session['cliente_id']).all()
    return render_template('carrinho.html', carrinho_items=carrinho_items)

@app.route('/remove_from_cart/<int:item_id>')
def remove_from_cart(item_id):
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    carrinho_item = Carrinho.query.get_or_404(item_id)
    if carrinho_item.cliente_id != session['cliente_id']:
        flash('Você não tem permissão para remover este item.', 'danger')
        return redirect(url_for('carrinho'))
    db.session.delete(carrinho_item)
    db.session.commit()
    flash('Produto removido do carrinho!', 'success')
    return redirect(url_for('carrinho'))

@app.route('/checkout')
def checkout():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    carrinho_items = Carrinho.query.filter_by(cliente_id=session['cliente_id']).all()
    
    if not carrinho_items:
        flash('Seu carrinho está vazio!', 'danger')
        return redirect(url_for('carrinho'))
    
    Carrinho.query.filter_by(cliente_id=session['cliente_id']).delete()
    db.session.commit()
    return render_template('pedido_realizado.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    form = AdminLoginForm()
    if form.validate_on_submit():
        if form.email.data == 'admin@example.com' and form.password.data == 'admin_password':
            session['admin'] = True
            return redirect(url_for('admin_panel'))
        else:
            flash('Login administrativo falhou. Verifique suas credenciais.', 'danger')
    return render_template('admin_login.html', form=form)

@app.route('/admin_panel')
def admin_panel():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    clientes = Cliente.query.all()
    produtos = Produto.query.all()
    return render_template('admin_panel.html', clientes=clientes, produtos=produtos)

@app.route('/delete_user/<int:cliente_id>')
def delete_user(cliente_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    cliente = Cliente.query.get_or_404(cliente_id)
    db.session.delete(cliente)
    db.session.commit()
    flash('Usuário excluído com sucesso!', 'success')
    return redirect(url_for('admin_panel'))

@app.route('/update_price/<int:produto_id>', methods=['GET', 'POST'])
def update_price(produto_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    produto = Produto.query.get_or_404(produto_id)
    if request.method == 'POST':
        novo_preco = request.form['novo_preco']
        produto.preco = novo_preco
        db.session.commit()
        flash('Preço do produto atualizado com sucesso!', 'success')
        return redirect(url_for('admin_panel'))
    return render_template('update_price.html', produto=produto)

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        cliente = Cliente.query.filter_by(email=form.email.data).first()
        if cliente:
            token = secrets.token_urlsafe(32)
            session['reset_token'] = token
            cliente.reset_token = token
            db.session.commit()
            return redirect(url_for('reset_password'))
        else:
            flash('E-mail não encontrado.', 'danger')
    return render_template('forgot_password.html', form=form)

@app.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    form = ResetPasswordForm()
    if 'reset_token' not in session:
        flash('Acesso não autorizado.', 'danger')
        return redirect(url_for('login'))
    if form.validate_on_submit():
        cliente = Cliente.query.filter_by(reset_token=session['reset_token']).first()
        if cliente:
            hashed_password = generate_password_hash(form.password.data, method='pbkdf2:sha256')
            cliente.senha = hashed_password
            cliente.reset_token = None
            db.session.commit()
            session.pop('reset_token', None)  
            flash('Sua senha foi redefinida com sucesso!', 'success')
            return redirect(url_for('login'))
        else:
            flash('Token inválido ou expirado.', 'danger')
            return redirect(url_for('forgot_password'))
    return render_template('reset_password.html', form=form)

@app.route('/teste')
def teste():
    BASE_URL = "http://127.0.0.1:5000"
    resultados = []

    # TESTE 1: Rota válida
    try:
        response_home = requests.get(f"{BASE_URL}/home")
        if response_home.status_code == 200:
            resultados.append("✅ PASSOU: Rota /home carregou corretamente (Status 200)")
        else:
            resultados.append(f"❌ FALHOU: Rota /home retornou {response_home.status_code}")
    except Exception as e:
        resultados.append(f"❌ ERRO: Não foi possível testar /home - {str(e)}")

    # TESTE 2: Rota inexistente
    try:
        response_404 = requests.get(f"{BASE_URL}/inexistente")
        if response_404.status_code == 404:
            resultados.append("✅ PASSOU: Erro 404 confirmado (Status 404)")
        else:
            resultados.append(f"❌ FALHOU: Rota inexistente retornou {response_404.status_code}")
    except Exception as e:
        resultados.append(f"❌ ERRO: Não foi possível testar rota inexistente - {str(e)}")

    return render_template('teste.html', resultados=resultados)

if __name__ == '__main__':
    app.run(debug=True)