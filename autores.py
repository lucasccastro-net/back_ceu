from flask import Blueprint, jsonify, request
from database import conectar_banco
from routes.auth import admin_obrigatorio

# Desenvolvido por Lucas Coelho De Castro
autores_bp = Blueprint("autores", __name__)


@autores_bp.get("/autores")
def listar_autores():
    conexao = conectar_banco()
    try:
        autores = conexao.execute("SELECT id, nome, nacionalidade FROM autores ORDER BY id").fetchall()
        dados = [dict(autor) for autor in autores]
        return jsonify({"erro": False, "dados": dados}), 200
    finally:
        conexao.close()


@autores_bp.get("/autores/<int:id>")
def buscar_autor(id):
    conexao = conectar_banco()
    try:
        autor = conexao.execute(
            "SELECT id, nome, nacionalidade FROM autores WHERE id = ?", (id,)
        ).fetchone()
        if autor is None:
            return jsonify({"erro": True, "mensagem": "Autor não encontrado", "status": 404}), 404
        return jsonify({"erro": False, "dados": dict(autor)}), 200
    finally:
        conexao.close()


@autores_bp.post("/autores")
@admin_obrigatorio
def cadastrar_autor(usuario):
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": True, "mensagem": "Envie os dados em JSON", "status": 400}), 400

    nome = dados.get("nome")
    nacionalidade = dados.get("nacionalidade")
    if not nome or not str(nome).strip():
        return jsonify({"erro": True, "mensagem": "O campo nome é obrigatório", "status": 400}), 400

    conexao = conectar_banco()
    try:
        cursor = conexao.execute(
            "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
            (str(nome).strip(), nacionalidade)
        )
        conexao.commit()
        autor = conexao.execute(
            "SELECT id, nome, nacionalidade FROM autores WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return jsonify({"erro": False, "mensagem": "Autor cadastrado com sucesso", "dados": dict(autor)}), 201
    finally:
        conexao.close()


@autores_bp.put("/autores/<int:id>")
@admin_obrigatorio
def atualizar_autor(id, usuario):
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": True, "mensagem": "Envie os dados em JSON", "status": 400}), 400

    nome = dados.get("nome")
    nacionalidade = dados.get("nacionalidade")
    if not nome or not str(nome).strip():
        return jsonify({"erro": True, "mensagem": "O campo nome é obrigatório", "status": 400}), 400

    conexao = conectar_banco()
    try:
        existente = conexao.execute("SELECT id FROM autores WHERE id = ?", (id,)).fetchone()
        if existente is None:
            return jsonify({"erro": True, "mensagem": "Autor não encontrado", "status": 404}), 404

        conexao.execute(
            "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
            (str(nome).strip(), nacionalidade, id)
        )
        conexao.commit()
        autor = conexao.execute(
            "SELECT id, nome, nacionalidade FROM autores WHERE id = ?", (id,)
        ).fetchone()
        return jsonify({"erro": False, "mensagem": "Autor atualizado com sucesso", "dados": dict(autor)}), 200
    finally:
        conexao.close()


@autores_bp.delete("/autores/<int:id>")
@admin_obrigatorio
def excluir_autor(id, usuario):
    conexao = conectar_banco()
    try:
        existente = conexao.execute("SELECT id FROM autores WHERE id = ?", (id,)).fetchone()
        if existente is None:
            return jsonify({"erro": True, "mensagem": "Autor não encontrado", "status": 404}), 404

        conexao.execute("DELETE FROM autores WHERE id = ?", (id,))
        conexao.commit()
        return jsonify({"erro": False, "mensagem": "Autor excluído com sucesso"}), 200
    except Exception:
        conexao.rollback()
        return jsonify({"erro": True, "mensagem": "Não é possível excluir autor vinculado a livros", "status": 409}), 409
    finally:
        conexao.close()
