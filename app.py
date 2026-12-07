import os
from flask import Flask, jsonify, make_response

from database import criar_tabelas
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp

# Desenvolvido por Lucas Coelho De Castro
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "biblioteca-secreta-desenvolvimento")
app.config["JWT_EXPIRATION_HOURS"] = 24

criar_tabelas()
app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)
app.register_blueprint(auth_bp)


@app.get("/")
def inicio():
    return jsonify({
        "erro": False,
        "mensagem": "API de Biblioteca",
        "rotas": ["/autores", "/livros", "/cadastro", "/login", "/perfil"]
    }), 200


@app.get("/status")
def verificacao():
    resposta = jsonify({"erro": False, "mensagem": "API em estabilidade", "nivel": "online"})
    resposta.status_code = 200
    resposta.headers["APIBiblioteca"] = "Versao4.0"
    return resposta


@app.errorhandler(404)
def rota_nao_encontrada(erro):
    return jsonify({"erro": True, "mensagem": "Rota não encontrada", "status": 404}), 404


@app.errorhandler(500)
def erro_interno(erro):
    return jsonify({"erro": True, "mensagem": "Erro interno do servidor", "status": 500}), 500


if __name__ == "__main__":
    app.run(debug=True)