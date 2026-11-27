from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length


class LoginForm(FlaskForm):
    email = EmailField('E-mail', validators=[DataRequired(), Email(), Length(max=160)])
    senha = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Entrar')
