from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import Blueprint, current_app, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash

from database import conectar_banco

# Desenvolvido por Lucas Coelho De Castro
auth_bp = Blueprint("auth", __name__)


def token_obrigatorio(funcao):
    @wraps(funcao)
    def protegida(*args, **kwargs):
        autorizacao = request.headers.get("Authorization", "")
        if not autorizacao.startswith("Bearer "):
            return jsonify({"erro": True, "mensagem": "Token JWT não informado", "status": 401}), 401

        token = autorizacao.split(" ", 1)[1].strip()
        try:
            dados = jwt.decode(
                token,
                current_app.config["SECRET_KEY"],
                algorithms=["HS256"]
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"erro": True, "mensagem": "Token expirado", "status": 401}), 401
        except jwt.InvalidTokenError:
            return jsonify({"erro": True, "mensagem": "Token inválido", "status": 401}), 401

        return funcao(dados, *args, **kwargs)
    return protegida


def admin_obrigatorio(funcao):
    @wraps(funcao)
    def protegida(*args, **kwargs):
        autorizacao = request.headers.get("Authorization", "")
        if not autorizacao.startswith("Bearer "):
            return jsonify({"erro": True, "mensagem": "Token JWT não informado", "status": 401}), 401

        token = autorizacao.split(" ", 1)[1].strip()
        try:
            usuario = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"erro": True, "mensagem": "Token expirado", "status": 401}), 401
        except jwt.InvalidTokenError:
            return jsonify({"erro": True, "mensagem": "Token inválido", "status": 401}), 401

        if usuario.get("perfil") != "administrador":
            return jsonify({"erro": True, "mensagem": "Acesso permitido apenas para administradores", "status": 403}), 403

        return funcao(*args, usuario=usuario, **kwargs)
    return protegida


@auth_bp.post("/cadastro")
def cadastrar_usuario():
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": True, "mensagem": "Envie os dados em JSON", "status": 400}), 400

    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")
    perfil = dados.get("perfil", "usuario")

    if not nome or not email or not senha:
        return jsonify({"erro": True, "mensagem": "Nome, email e senha são obrigatórios", "status": 400}), 400
    if perfil not in ("usuario", "administrador"):
        return jsonify({"erro": True, "mensagem": "Perfil inválido. Use usuario ou administrador", "status": 400}), 400

    conexao = conectar_banco()
    try:
        cursor = conexao.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (str(nome).strip(), str(email).strip().lower(), generate_password_hash(str(senha)), perfil)
        )
        conexao.commit()
        return jsonify({
            "erro": False,
            "mensagem": "Usuário cadastrado com sucesso",
            "dados": {"id": cursor.lastrowid, "nome": str(nome).strip(), "email": str(email).strip().lower(), "perfil": perfil}
        }), 201
    except Exception:
        conexao.rollback()
        return jsonify({"erro": True, "mensagem": "Email já cadastrado", "status": 409}), 409
    finally:
        conexao.close()


@auth_bp.post("/login")
def login():
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": True, "mensagem": "Envie os dados em JSON", "status": 400}), 400

    email = dados.get("email")
    senha = dados.get("senha")
    if not email or not senha:
        return jsonify({"erro": True, "mensagem": "Email e senha são obrigatórios", "status": 400}), 400

    conexao = conectar_banco()
    try:
        usuario = conexao.execute(
            "SELECT id, nome, email, senha, perfil FROM usuarios WHERE email = ?",
            (str(email).strip().lower(),)
        ).fetchone()
    finally:
        conexao.close()

    if usuario is None or not check_password_hash(usuario["senha"], str(senha)):
        return jsonify({"erro": True, "mensagem": "Credenciais inválidas", "status": 401}), 401

    agora = datetime.now(timezone.utc)
    payload = {
        "id": usuario["id"],
        "nome": usuario["nome"],
        "email": usuario["email"],
        "perfil": usuario["perfil"],
        "iat": agora,
        "exp": agora + timedelta(hours=int(current_app.config["JWT_EXPIRATION_HOURS"]))
    }
    token = jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")

    return jsonify({
        "erro": False,
        "mensagem": "Login realizado com sucesso",
        "token": token,
        "perfil": usuario["perfil"]
    }), 200


@auth_bp.get("/perfil")
@token_obrigatorio
def perfil(usuario):
    return jsonify({
        "erro": False,
        "dados": {
            "id": usuario["id"],
            "nome": usuario["nome"],
            "email": usuario["email"],
            "perfil": usuario["perfil"]
        }
    }), 200
