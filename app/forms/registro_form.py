from flask_wtf import FlaskForm
from wtforms import StringField, EmailField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo


class RegistroForm(FlaskForm):
    nome = StringField('Nome completo', validators=[DataRequired(), Length(min=3, max=120)])
    email = EmailField('E-mail', validators=[DataRequired(), Email(), Length(max=160)])
    senha = PasswordField('Senha', validators=[DataRequired(), Length(min=8, message='A senha deve ter pelo menos 8 caracteres.')])
    confirmar_senha = PasswordField('Confirmar senha', validators=[DataRequired(), EqualTo('senha', message='As senhas não conferem.')])
    submit = SubmitField('Criar conta de colaborador')
