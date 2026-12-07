# API REST da Biblioteca

Projeto desenvolvido por Lucas Coelho De Castro.

## Instalação

```powershell
pip install -r requirements.txt
python app.py
```

A API inicia em `http://127.0.0.1:5000`.

## Autenticação

Cadastre um usuário como administrador:

```json
POST /cadastro
{"nome":"Admin","email":"admin@biblioteca.com","senha":"123456","perfil":"administrador"}
```

Depois faça login em `POST /login` e envie o token:

```text
Authorization: Bearer SEU_TOKEN
```

## Endpoints principais

- `GET /autores`
- `GET /autores/<id>`
- `POST /autores`
- `PUT /autores/<id>`
- `DELETE /autores/<id>`
- `GET /livros`
- `GET /livros/<id>`
- `POST /livros`
- `PUT /livros/<id>`
- `DELETE /livros/<id>`
- `POST /cadastro`
- `POST /login`
- `GET /perfil`

As operações de cadastro, atualização e exclusão exigem token de administrador.
