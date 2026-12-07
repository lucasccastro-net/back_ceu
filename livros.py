from flask import Blueprint, jsonify, request
from database import conectar_banco
from routes.auth import admin_obrigatorio

# Desenvolvido por Lucas Coelho De Castro
livros_bp = Blueprint("livros", __name__)


def selecionar_livro(conexao, id):
    return conexao.execute("""
        SELECT livros.id, livros.titulo, livros.ano,
               autores.id AS autor_id, autores.nome AS autor,
               autores.nacionalidade
        FROM livros
        JOIN autores ON livros.autor_id = autores.id
        WHERE livros.id = ?
    """, (id,)).fetchone()


@livros_bp.get("/livros")
def listar_livros():
    conexao = conectar_banco()
    try:
        livros = conexao.execute("""
            SELECT livros.id, livros.titulo, livros.ano,
                   autores.id AS autor_id, autores.nome AS autor,
                   autores.nacionalidade
            FROM livros
            JOIN autores ON livros.autor_id = autores.id
            ORDER BY livros.id
        """).fetchall()
        return jsonify({"erro": False, "dados": [dict(livro) for livro in livros]}), 200
    finally:
        conexao.close()


@livros_bp.get("/livros/<int:id>")
def buscar_livro(id):
    conexao = conectar_banco()
    try:
        livro = selecionar_livro(conexao, id)
        if livro is None:
            return jsonify({"erro": True, "mensagem": "Livro não encontrado", "status": 404}), 404
        return jsonify({"erro": False, "dados": dict(livro)}), 200
    finally:
        conexao.close()


@livros_bp.post("/livros")
@admin_obrigatorio
def cadastrar_livro(usuario):
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": True, "mensagem": "Envie os dados em JSON", "status": 400}), 400

    titulo = dados.get("titulo")
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")
    if not titulo or not str(titulo).strip():
        return jsonify({"erro": True, "mensagem": "O campo titulo é obrigatório", "status": 400}), 400
    if autor_id is None:
        return jsonify({"erro": True, "mensagem": "O campo autor_id é obrigatório", "status": 400}), 400

    conexao = conectar_banco()
    try:
        autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
        if autor is None:
            return jsonify({"erro": True, "mensagem": "Autor relacionado não encontrado", "status": 404}), 404

        cursor = conexao.execute(
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
            (str(titulo).strip(), ano, autor_id)
        )
        conexao.commit()
        livro = selecionar_livro(conexao, cursor.lastrowid)
        return jsonify({"erro": False, "mensagem": "Livro cadastrado com sucesso", "dados": dict(livro)}), 201
    finally:
        conexao.close()


@livros_bp.put("/livros/<int:id>")
@admin_obrigatorio
def atualizar_livro(id, usuario):
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": True, "mensagem": "Envie os dados em JSON", "status": 400}), 400

    titulo = dados.get("titulo")
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")
    if not titulo or not str(titulo).strip():
        return jsonify({"erro": True, "mensagem": "O campo titulo é obrigatório", "status": 400}), 400
    if autor_id is None:
        return jsonify({"erro": True, "mensagem": "O campo autor_id é obrigatório", "status": 400}), 400

    conexao = conectar_banco()
    try:
        existente = conexao.execute("SELECT id FROM livros WHERE id = ?", (id,)).fetchone()
        if existente is None:
            return jsonify({"erro": True, "mensagem": "Livro não encontrado", "status": 404}), 404

        autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
        if autor is None:
            return jsonify({"erro": True, "mensagem": "Autor relacionado não encontrado", "status": 404}), 404

        conexao.execute(
            "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
            (str(titulo).strip(), ano, autor_id, id)
        )
        conexao.commit()
        livro = selecionar_livro(conexao, id)
        return jsonify({"erro": False, "mensagem": "Livro atualizado com sucesso", "dados": dict(livro)}), 200
    finally:
        conexao.close()


@livros_bp.delete("/livros/<int:id>")
@admin_obrigatorio
def excluir_livro(id, usuario):
    conexao = conectar_banco()
    try:
        existente = conexao.execute("SELECT id FROM livros WHERE id = ?", (id,)).fetchone()
        if existente is None:
            return jsonify({"erro": True, "mensagem": "Livro não encontrado", "status": 404}), 404

        conexao.execute("DELETE FROM livros WHERE id = ?", (id,))
        conexao.commit()
        return jsonify({"erro": False, "mensagem": "Livro excluído com sucesso"}), 200
    finally:
        conexao.close()
