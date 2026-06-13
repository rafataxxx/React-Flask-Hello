import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from api.utils import APIException, generate_sitemap
from api.models import db, User
from api.admin import setup_admin

# 1. IMPORTAMOS LAS HERRAMIENTAS DE JWT
from flask_jwt_extended import create_access_token
from flask_jwt_extended import get_jwt_identity
from flask_jwt_extended import jwt_required
from flask_jwt_extended import JWTManager

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace(
        "postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 2. CONFIGURACIÓN Y INICIALIZACIÓN DE JWT
app.config["JWT_SECRET_KEY"] = os.environ.get(
    'JWT_SECRET', 'super-secret-key-change-this')
jwt = JWTManager(app)

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)


@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code


@app.route('/')
def sitemap():
    return generate_sitemap(app)

# 1. REGISTRO (SIGNUP)


@app.route('/signup', methods=['POST'])
def handle_signup():
    body = request.get_json()

    if "email" not in body or "password" not in body:
        return jsonify({"msg": "Email y contraseña son requeridos"}), 400

    user_exists = User.query.filter_by(email=body["email"]).first()
    if user_exists:
        return jsonify({"msg": "El correo ya está registrado"}), 400

    new_user = User(email=body["email"],
                    password=body["password"], is_active=True)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"msg": "Usuario creado con éxito", "user": new_user.serialize()}), 201


# 2. INICIO DE SESIÓN (LOGIN)
@app.route('/login', methods=['POST'])
def handle_login():
    body = request.get_json()

    if "email" not in body or "password" not in body:
        return jsonify({"msg": "Faltan datos obligatorios"}), 400

    # Buscamos al usuario por correo y contraseña
    user = User.query.filter_by(
        email=body["email"], password=body["password"]).first()
    if not user:
        return jsonify({"msg": "Credenciales inválidas"}), 401

    # Generamos el token de acceso usando el ID del usuario como identidad
    access_token = create_access_token(identity=str(user.id))

    return jsonify({"token": access_token, "user": user.serialize()}), 200


# 3. RUTA PRIVADA (PROTEGIDA)
@app.route('/private', methods=['GET'])
@jwt_required()  # <-- Este decorador bloquea la ruta a usuarios no autenticados
def handle_private():

    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"msg": "Usuario no encontrado"}), 404

    return jsonify({
        "msg": f"Bienvenido a tu panel privado, usuario {user.email}!",
        "secret_data": "Este contenido es top secret y solo tú puedes verlo."
    }), 200


if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
