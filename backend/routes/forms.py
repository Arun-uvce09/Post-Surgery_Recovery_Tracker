from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import InputRequired, Length, Regexp

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[InputRequired(), Length(min=4)])
    password = PasswordField('Password', validators=[
        InputRequired(),
        Length(min=6, message='Password must be at least 6 characters.'),
        Regexp('^[a-zA-Z0-9]+$', message='Password must be alphanumeric.')
    ])
    role = SelectField('Role', choices=[('admin', 'Admin'), ('user', 'User')])
    submit = SubmitField('Register')
