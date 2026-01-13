from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField, IntegerField, FloatField
from wtforms.fields import TimeField, DateField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, NumberRange, Optional


from app import db, bcrypt, app
from app.models import Usuario, Viagem


class UsuarioForm(FlaskForm):
    nome = StringField('Nome', validators=[DataRequired()])
    sobrenome = StringField('Sobrenome', validators=[DataRequired()])
    email = StringField('E-Mail', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired()])
    confirmacao_senha = PasswordField('Senha', validators=[DataRequired(), EqualTo('senha')])
    role = StringField('Status', validators=[DataRequired()])
    btnSubmit = SubmitField('Cadastrar')

    # Validação do email
    def validade_email(self, email):
        if Usuario.query.filter(email=email.data).first():
            return ValidationError('Usuário já cadastrado com esse E-Mail!')
        

    # Salvar no banco de dados
    def save(self):
        senha = bcrypt.generate_password_hash(self.senha.data.encode('utf-8')) # Senha criptografada
        user = Usuario(
            nome = self.nome.data,
            sobrenome = self.sobrenome.data,
            email = self.email.data,
            senha = senha,
            role = self.role.data
        )

        db.session.add(user)
        db.session.commit()

        return user


class LoginForm(FlaskForm):
    email = StringField('E-Mail', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired()])
    btnSubmit = SubmitField('Entrar')

    def login(self):
        user = Usuario.query.filter_by(email=self.email.data).first()

        # Verifica se o usuário existe
        if user:
            if bcrypt.check_password_hash(user.senha, self.senha.data.encode('utf-8')):   # Verifica se a senha é válida
                # Retorna o usuário
                return user
            else:
                return Exception('Senha Incorrecta!')
        else:
            return Exception('Usuário não encontrado!')
        



class CriarViagemForm(FlaskForm):
    origem = StringField('Origem', validators=[DataRequired()])
    destino = StringField('Destino', validators=[DataRequired()])
    data = DateField('Data', format='%Y-%m-%d', validators=[DataRequired()])
    horario = TimeField('Hora', format='%H:%M', validators=[DataRequired()])
    preco = FloatField('Preço', validators=[DataRequired(), NumberRange(min=0)])
    vagas_disponiveis = IntegerField('Vagas Disponíveis', validators=[DataRequired(), NumberRange(min=1)])
    btnSubmit = SubmitField('Criar Viagem')

    def salvar(self):
        viagem = Viagem(
            origem=self.origem.data,
            destino=self.destino.data,
            data=self.data.data,
            horario=self.horario.data,
            preco=self.preco.data,
            vagas_disponiveis=self.vagas_disponiveis.data
        )
        db.session.add(viagem)
        db.session.commit()


class PesquisaViagemForm(FlaskForm):
    destino = StringField('Destino', validators=[DataRequired()])
    btnSubmit = SubmitField('Pesquisar')




    