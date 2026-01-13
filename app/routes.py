from app import app, db
from flask import render_template, redirect, url_for, request
from flask_login import login_user, logout_user, current_user, login_required

from app.models import Viagem, Reserva
from app.forms import UsuarioForm, LoginForm, CriarViagemForm, PesquisaViagemForm
from app.utils.decorators import admin_required

# Rota para a página inicial
@app.route('/', methods=['GET', 'POST'])
def pagina_inicial():
    form = PesquisaViagemForm()
    viagens = None

    if form.validate_on_submit():
        viagens = Viagem.query.filter(Viagem.destino.ilike(f'%{form.destino.data}%')).all()
    return render_template('index.html', form=form, viagens=viagens)

# Rota para o login
@app.route('/login/', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = form.login()
        login_user(user, remember=True)
        return redirect(url_for('pagina_inicial'))
    
    return render_template('login.html', form=form)


# Rota para fazer cadastro
@app.route('/cadastro/', methods=['GET', 'POST'])
def cadastro():
    form = UsuarioForm()
    if form.validate_on_submit():
        user = form.save()
        login_user(user, remember=True)
        return redirect(url_for('pagina_inicial'))
    return render_template('cadastro.html', form=form)

# Rota para terminar sessão
@app.route('/sair/')
@login_required
def logout():
    logout_user()
    return redirect(url_for('pagina_inicial'))


# Rota para mostrar as viagens disponíveis
@app.route('/viagem/lista/')
def viagemLista():
    viagens = Viagem.query.all()
    return render_template('viagem_lista.html', viagens=viagens)



# Rota para fazer reserva de viagem (Usuário)
@app.route('/viagens/<int:viagem_id>/reservar/', methods=['POST'])
@login_required
def reservar_viagem(viagem_id):
    viagem = Viagem.query.get_or_404(viagem_id)

    if viagem.vagas_disponiveis <= 0:
        return "Não há vagas disponíveis", 400

    reserva = Reserva(
        user_id=current_user.id,
        viagem_id=viagem.id
    )

    viagem.vagas_disponiveis -= 1

    db.session.add(reserva)
    db.session.commit()

    return redirect(url_for('minhas_reservas'))


# Rota para ver as reservas do usuário
@app.route('/minhas-reservas/')
@login_required
def minhas_reservas():
    reservas = current_user.reservas
    return render_template('minhas_reservas.html', reservas=reservas)


# Rota para o painel administrativo
@app.route('/admin/')
@login_required
@admin_required
def admin_dashboard():
    return render_template('admin_painel.html')



# Rota para criar viagem (Admin)
@app.route('/admin/viagens/nova/', methods=['GET', 'POST'])
@login_required
@admin_required
def criar_viagem():
    form = CriarViagemForm()
    if form.validate_on_submit():
        form.salvar()
        return redirect(url_for('viagemLista'))
    
    return render_template('criar_viagem.html', form=form)


# Rota para editar viagem (Admin)
@app.route('/admin/viagens/<int:id>/editar/', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_viagem(id):
    viagem = Viagem.query.get_or_404(id)
    form = CriarViagemForm(obj=viagem)

    if form.validate_on_submit():
        form.populate_obj(viagem)
        db.session.commit()
        return redirect(url_for('viagemLista'))

    return render_template('editar_viagem.html', form=form)


# Rota para excluir viagem (Admin)
@app.route('/admin/viagens/<int:id>/excluir/', methods=['POST'])
@login_required
@admin_required
def excluir_viagem(id):
    viagem = Viagem.query.get_or_404(id)
    db.session.delete(viagem)
    db.session.commit()
    return redirect(url_for('viagemLista'))



# Rota para ver reservas (Admin)
@app.route('/admin/reservas/')
@login_required
@admin_required
def admin_reservas():
    reservas = Reserva.query.all()
    return render_template('admin_reservas.html', reservas=reservas)

