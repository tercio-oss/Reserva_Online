from functools import wraps
from flask import abort
from flask_login import current_user



def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Garante que o usuário esteja autenticado
        if not current_user.is_authenticated:
            abort(401)  # Não autenticado

        # Verifica se o usuário é ADMIN
        if current_user.role != 'ADMIN':
            abort(403)  # Proibido

        return f(*args, **kwargs)
    return decorated_function