from flask import Flask, redirect, url_for, flash, request, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from flask_login import UserMixin, LoginManager, login_user, logout_user, current_user
from datetime import datetime
import os
from sqlalchemy import Enum
from sqlalchemy.sql import text


app = Flask(__name__, template_folder='templates')
app.config.from_pyfile('config.py')
db = SQLAlchemy(app)
login_manager = LoginManager(app)

# Defina a pasta onde os arquivos enviados serão armazenados
app.config['UPLOAD_FOLDER'] = 'uploads'

# Defina as extensões de arquivo permitidas para upload
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif'}

# Models do banco de dados
class Cliente(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    empresa_id = db.Column(db.Integer, nullable=False)
    nome = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True)
    senha = db.Column(db.String(255), nullable=False)
    placa = db.Column(db.String(7), nullable=False, unique=True)

    def to_dict(self):
        return {
            'id': self.id,
            'empresa_id': self.empresa_id,
            'nome': self.nome,
            'email': self.email,
            'placa': self.placa
        }

class Empresa(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    nome_empresa = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True)
    senha = db.Column(db.String(255), nullable=False)
    cep = db.Column(db.String(9), nullable=False)
    endereco = db.Column(db.String(255), nullable=False)
    bairro = db.Column(db.String(255), nullable=False)
    cidade = db.Column(db.String(255), nullable=False)
    vagas = db.Column(db.Integer, nullable=False)
    tipo_preco = db.Column(Enum('Por hora', 'Diária'), nullable=False)
    preco = db.Column(db.Numeric(10, 2), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'nome_empresa': self.nome_empresa,
            'email': self.email,
            'cep': self.cep,
            'endereco': self.endereco,
            'bairro': self.bairro,
            'cidade': self.cidade,
            'vagas': self.vagas,
            'tipo_preco': self.tipo_preco,
            'preco': self.preco
        }

class ClienteEstacionado(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    empresa_id = db.Column(db.Integer, nullable=False)
    cliente_id = db.Column(db.Integer, nullable=False)
    data_chegada = db.Column(db.DateTime, nullable=False)
    data_saida = db.Column(db.DateTime)

    def to_dict(self):
        return {
            'id': self.id,
            'empresa_id': self.empresa_id,
            'cliente_id': self.cliente_id,
            'data_chegada': self.data_chegada,
            'data_saida': self.data_saida
        }

@login_manager.user_loader
def load_user(user_id):
    # Retorna o usuário com base no ID
    cliente = Cliente.query.get(int(user_id))
    if cliente:
        return cliente
    else:
        return Empresa.query.get(int(user_id))

@app.route('/')
def root():
    return redirect('/index.html')

@app.route('/index.html')
def index():
    return render_template("index.html")

@app.route('/cliente.html')
def cliente_html():
    return render_template('cliente.html')
@app.route('/login.html')
def logar():
    return render_template('login.html')
@app.route('/empresa.html')
def empresa_html():
    return render_template('empresa.html')
@app.route('/processar_placa', methods=['POST'])
def processar_placa():
    dados_placa = request.json
    placa = dados_placa.get('placa')
    
    # Realize operações no banco de dados aqui, como procurar a placa
    # Se a placa for encontrada, realize as ações necessárias
    
    # Verifique se o usuário está logado e se é um cliente
    if current_user.is_authenticated and isinstance(current_user, Cliente):
        # Verifique se a placa detectada pertence ao cliente logado
        if current_user.placa == placa:
            return redirect(url_for('telafinal'))
    
    return 'Placa processada com sucesso'

@app.route('/cadastrar_cliente', methods=['POST'])
def cadastrar_cliente():
    if request.method == 'POST':
        # Retrieve data from the form
        nome = request.form['event-nome']
        email = request.form['event-email']
        senha = request.form['event-senha']
        placa = request.form['plate-number']
        nome_empresa = request.form['event-empresa']
        
        # Check if the email or plate number already exists in the database
        existing_cliente = Cliente.query.filter_by(email=email).first()
        if existing_cliente:
            return 'Este email já está em uso!'
        
        existing_placa = Cliente.query.filter_by(placa=placa).first()
        if existing_placa:
            return 'Esta placa já está em uso!'
        
        empresa = Empresa.query.filter_by(nome_empresa=nome_empresa).first()
        if not empresa:
            return 'Empresa não encontrada'
        
        
        # Create a new Cliente instance
        new_cliente = Cliente(nome=nome, empresa_id=empresa.id, email=email, senha=senha, placa=placa)
        
        # Add the new cliente to the database
        db.session.add(new_cliente)
        db.session.commit()
        
        return render_template("index.html")
    else:
        return 'Método não permitido!'

@app.route('/cadastrar_empresa', methods=['POST'])
def cadastrar_empresa():
    if request.method == 'POST':
        # Retrieve data from the form
        nome_empresa = request.form['company-name']
        email = request.form['email']
        senha = request.form['password']
        cep = request.form['cep']
        endereco = request.form['address']
        bairro = request.form['bairro']
        cidade = request.form['cidade']
        vagas = request.form['vacancies']
        tipo_preco = request.form['price-type']
        preco = request.form['money']
        
        # Check if the email already exists in the database
        existing_empresa = Empresa.query.filter_by(email=email).first()
        if existing_empresa:
            return 'Este email já está em uso!'
        
        # Create a new Empresa instance
        new_empresa = Empresa(nome_empresa=nome_empresa, email=email, senha=senha, cep=cep, endereco=endereco,
                              bairro=bairro, cidade=cidade, vagas=vagas, tipo_preco=tipo_preco, preco=preco)
        
        # Add the new empresa to the database
        db.session.add(new_empresa)
        db.session.commit()
        
        return redirect(url_for('index'))
    else:
        return 'Método não permitido!'

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['event-email']
        senha = request.form['event-senha']
        
        # Verifica se o usuário é um cliente
        cliente = Cliente.query.filter_by(email=email, senha=senha).first()
        if cliente:
            login_user(cliente)
            return render_template('telafinal.html', clienteId=cliente.id)
        
        # Verifica se o usuário é uma empresa
        empresa = Empresa.query.filter_by(email=email, senha=senha).first()
        if empresa:
            login_user(empresa)
            return render_template('pesqemp.html', empresaId=empresa.id)

        
        # Se nenhum usuário for encontrado, exibe uma mensagem de erro
        flash('Credenciais inválidas. Por favor, tente novamente.', 'error')
        return render_template('login.html')
    else:
        return render_template('login.html')
    

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/empresa')
def empresa():
    if current_user.is_authenticated and isinstance(current_user, Empresa):
        return render_template('pesqemp.html')
    else:
        flash('Acesso não autorizado.', 'error')
        return redirect(url_for('index'))

@app.route('/cliente')
def cliente():
    if current_user.is_authenticated and isinstance(current_user, Cliente):
        return render_template('pesqclnt.html')
    else:
        flash('Acesso não autorizado.', 'error')
        return redirect(url_for('index'))
    
@app.route('/telafinal.html')
def telafinal():
    return render_template('telafinal.html')

@app.route('/empresas/<int:empresa_id>/clientes-estacionados', methods=['GET'])
def buscar_clientes_estacionados_pela_empresa(empresa_id):
    if request.method == 'GET':      
        clientes_estacionado = ClienteEstacionado.query.filter_by(empresa_id=empresa_id, data_saida=None).all()
        clientes_estacionado_ids = [cliente.cliente_id for cliente in clientes_estacionado]

        clientes = Cliente.query.filter(Cliente.id.in_(clientes_estacionado_ids)).all()

        items_dict = list(map(lambda item: item.to_dict(), clientes))
        return items_dict
    else:
        return 'Método não permitido!'

@app.route('/empresas/<int:empresa_id>/clientes-estacionados', methods=['POST'])
def adicionar_estacionamento(empresa_id):
    if request.method == 'POST':      
        if request.is_json:
            dados = request.json

            placa = dados.get('placa')

            clienteJaCadastrado = Cliente.query.filter_by(empresa_id=empresa_id, placa=placa).first()
            if not clienteJaCadastrado:
                return jsonify({"mensagem": "Cliente não cadastrado na empresa"}), 400

            clienteEstacionado = ClienteEstacionado(empresa_id=empresa_id, cliente_id=clienteJaCadastrado.id, data_chegada=datetime.now())
            db.session.add(clienteEstacionado)
            db.session.commit()

            return clienteEstacionado.to_dict()
        else:
            return jsonify({"mensagem": "Corpo da requisição não está em formato JSON"}), 400
    else:
        return jsonify({"mensagem": "Método não permitido"}), 405

@app.route('/pesquisar_estacionamento', methods=['POST'])
def teste():
    if request.method == 'POST':      
        nome = request.form['event-nome']

    

@app.route('/empresas/<int:empresa_id>/clientes', methods=['PUT'])
def finalizar_estacionamento(empresa_id):
    if request.method == 'PUT':      
        if request.is_json:
            dados = request.json

            placa = dados.get('placa')

            clienteJaCadastrado = Cliente.query.filter_by(empresa_id=empresa_id, placa=placa).first()
            if not clienteJaCadastrado:
                return jsonify({"mensagem": "Cliente não cadastrad  o na empresa"}), 400

            clienteEstacionado= ClienteEstacionado.query.filter_by(empresa_id=empresa_id, cliente_id=clienteJaCadastrado.id, data_saida=None).first()
            clienteEstacionado.data_saida = datetime.now()

            db.session.commit()

            render_template('telafinal.html')

            return clienteEstacionado.to_dict()
        else:
            return jsonify({"mensagem": "Corpo da requisição não está em formato JSON"}), 400
    else:
        return jsonify({"mensagem": "Método não permitido"}), 405
    

@app.route('/clientes/<int:cliente_id>', methods=['GET'])
def buscar_dados_estacionamento_por_nome_empresa(cliente_id):
    if request.method == 'GET':
        
        query = text("""
            SELECT c.placa AS placa, e.nome_empresa AS nomeEmpresa, e.preco AS preco, ce.data_chegada AS dataChegada
            FROM cliente_estacionado ce 
            JOIN cliente c ON c.id = ce.cliente_id 
            JOIN empresa e ON e.id = ce.empresa_id 
            WHERE c.id = :cliente_id AND ce.data_saida IS NULL
        """)
        
        resultado = db.session.execute(query, {'cliente_id': cliente_id}).fetchall()
        
        if not resultado:
            return jsonify({"mensagem": "Nenhum veículo estacionado encontrado"}), 404

        resultados = []
        for row in resultado:
            resultado_dict = {
                "nomeEmpresa": row[1],
                "taxa": row[2],
                "placa": row[0],
                "dataChegada": row[3] 
            }
            resultados.append(resultado_dict)

        return jsonify(resultados), 200
    else:
        return jsonify({"mensagem": "Método não permitido"}), 405

if __name__ == "__main__":
    app.run(debug=True)