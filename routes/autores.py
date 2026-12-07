from flask import Blueprint, jsonify, request
from database import conectar_banco
from routes.auth import admin_obrigatorio

# Desenvolvido por Lucas Coelho De Castro
autores_bp = Blueprint("autores", __name__)


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conexao = conectar_banco()
    try:
        autores = conexao.execute(
            """
        SELECT * FROM autores
        ORDER BY id
        """
        ).fetchall()

        resultado = []

        for autor in autores:
            resultado.append(
                {
                    "id": autor["id"],
                    "nome": autor["nome"],
                    "nacionalidade": autor["nacionalidade"],
                }
            )

        return jsonify(resultado), 200

    finally:
        conexao.close()


@autores_bp.route("/autores/<int:id>", methods=["GET"])
def buscar_autor(id):
    conexao = conectar_banco()
    try:
        autor = conexao.execute(
            "SELECT * FROM autores WHERE id = ?", (id,)
        ).fetchone()

        if autor is None:
            return jsonify(
                {"erro": True, "mensagem": "Autor não encontrado", "status": 404}
            ), 404

        return jsonify(
            {
                "id": autor["id"],
                "nome": autor["nome"],
                "nacionalidade": autor["nacionalidade"],
            }
        ), 200
    finally:
        conexao.close()


@autores_bp.route("/autores", methods=["POST"])
@admin_obrigatorio
def cadastrar_autor(usuario):
    dados = request.get_json(silent=True)

    if not dados:
        return (
            jsonify(
                {"erro": True, "mensagem": "Envie os dados em JSON", "status": 400}
            ),
            400,
        )

    nome = dados.get("nome")
    nacionalidade = dados.get("nacionalidade")

    if not nome:
        return (
            jsonify(
                {"erro": True, "mensagem": "O campo nome é obrigatório", "status": 400}
            ),
            400,
        )

    conexao = conectar_banco()
    try:
        cursor = conexao.execute(
            "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)", (nome, nacionalidade)
        )
        conexao.commit()

        autor = conexao.execute(
            "SELECT * FROM autores WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()

        return (
            jsonify(
                {
                    "erro": False,
                    "mensagem": "Autor cadastrado com sucesso",
                    "dados": {
                        "id": autor["id"],
                        "nome": autor["nome"],
                        "nacionalidade": autor["nacionalidade"],
                    },
                }
            ),
            201,
        )
    finally:
        conexao.close()


@autores_bp.route("/autores/<int:id>", methods=["PUT"])
@admin_obrigatorio
def atualizar_autor(id, usuario):
    dados = request.get_json(silent=True)

    if not dados:
        return (
            jsonify(
                {"erro": True, "mensagem": "Envie os dados em JSON", "status": 400}
            ),
            400,
        )

    nome = dados.get("nome")
    nacionalidade = dados.get("nacionalidade")

    if not nome:
        return (
            jsonify(
                {"erro": True, "mensagem": "O campo nome é obrigatório", "status": 400}
            ),
            400,
        )

    conexao = conectar_banco()
    try:
        autor = conexao.execute(
            "SELECT * FROM autores WHERE id = ?", (id,)
        ).fetchone()

        if autor is None:
            return jsonify({"erro": True, "mensagem": "Autor não encontrado", "status": 404}), 404

        conexao.execute(
            "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
            (nome, nacionalidade, id),
        )
        conexao.commit()

        autor_atualizado = conexao.execute(
            "SELECT * FROM autores WHERE id = ?", (id,)
        ).fetchone()

        return (
            jsonify(
                {
                    "erro": False,
                    "mensagem": "Autor atualizado com sucesso",
                    "dados": {
                        "id": autor_atualizado["id"],
                        "nome": autor_atualizado["nome"],
                        "nacionalidade": autor_atualizado["nacionalidade"],
                    },
                }
            ),
            200,
        )
    finally:
        conexao.close()


@autores_bp.route("/autores/<int:id>", methods=["DELETE"])
@admin_obrigatorio
def excluir_autor(id, usuario):
    conexao = conectar_banco()
    try:
        autor = conexao.execute(
            "SELECT * FROM autores WHERE id = ?", (id,)
        ).fetchone()

        if autor is None:
            return jsonify({"erro": True, "mensagem": "Autor não encontrado", "status": 404}), 404

        livro = conexao.execute(
            "SELECT id FROM livros WHERE autor_id = ?", (id,)
        ).fetchone()

        if livro:
            return jsonify(
                {
                    "erro": True,
                    "mensagem": "Não é possível excluir um autor vinculado a livros",
                    "status": 409,
                }
            ), 409

        conexao.execute("DELETE FROM autores WHERE id = ?", (id,))
        conexao.commit()

        return jsonify({"erro": False, "mensagem": "Autor excluído com sucesso"}), 200
    finally:
        conexao.close()
