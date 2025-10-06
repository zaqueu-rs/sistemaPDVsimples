import sqlite3
from datetime import date

# ---------------------------
# Função para conectar ao banco e criar tabelas
# ---------------------------
def conectar():
    conn = sqlite3.connect("vendas.db")  # Cria/abre o banco
    cursor = conn.cursor()

    # Criar tabela de produtos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        preco REAL NOT NULL,
        estoque INTEGER NOT NULL
    )
    """)

    # Criar tabela de vendas
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vendas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        produto_id INTEGER,
        quantidade INTEGER,
        total REAL,
        data TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    return conn


# ---------------------------
# Cadastrar novo produto
# ---------------------------
def cadastrar_produto(nome, preco, estoque):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO produtos (nome, preco, estoque) VALUES (?, ?, ?)",
        (nome, preco, estoque)
    )
    conn.commit()
    conn.close()


# ---------------------------
# Listar todos os produtos
# ---------------------------
def listar_produtos():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, preco, estoque FROM produtos")
    produtos = cursor.fetchall()
    conn.close()
    return produtos


# ---------------------------
# Pesquisar produto pelo nome
# ---------------------------
def pesquisar_produto(nome):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, nome, preco, estoque FROM produtos WHERE nome LIKE ?",
        ('%' + nome + '%',)
    )
    produtos = cursor.fetchall()
    conn.close()
    return produtos


# ---------------------------
# Atualizar nome e preço de um produto
# ---------------------------
def atualizar_preco(produto_id, novo_nome, novo_preco):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE produtos SET nome=?, preco=? WHERE id=?",
        (novo_nome, novo_preco, produto_id)
    )
    conn.commit()
    conn.close()


# ---------------------------
# Reabastecer estoque de um produto
# ---------------------------
def reabastecer_estoque(produto_id, quantidade):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE produtos SET estoque = estoque + ? WHERE id=?",
        (quantidade, produto_id)
    )
    conn.commit()
    conn.close()


# ---------------------------
# Excluir produto
# ---------------------------
def excluir_produto(produto_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM produtos WHERE id=?", (produto_id,))
    conn.commit()
    conn.close()


# ---------------------------
# Registrar venda e atualizar estoque
# ---------------------------
def registrar_venda(produto_id, quantidade):
    conn = conectar()
    cursor = conn.cursor()

    # Buscar produto
    cursor.execute("SELECT nome, preco, estoque FROM produtos WHERE id=?", (produto_id,))
    produto = cursor.fetchone()
    if not produto:
        conn.close()
        return None, "Produto não encontrado!"

    nome, preco, estoque = produto

    # Verificar estoque
    if quantidade > estoque:
        conn.close()
        return None, "Estoque insuficiente!"

    total = preco * quantidade

    # Atualizar estoque
    cursor.execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id=?",
        (quantidade, produto_id)
    )

    # Registrar venda
    cursor.execute(
        "INSERT INTO vendas (produto_id, quantidade, total) VALUES (?, ?, ?)",
        (produto_id, quantidade, total)
    )

    conn.commit()
    conn.close()
    return {"nome": nome, "preco": preco, "quantidade": quantidade, "total": total}, None


# ---------------------------
# Listar vendas do dia atual
# ---------------------------
def listar_vendas_diarias():
    conn = conectar()
    cursor = conn.cursor()
    hoje = date.today().strftime("%Y-%m-%d")
    cursor.execute("""
        SELECT v.id, p.nome, v.quantidade, v.total
        FROM vendas v
        JOIN produtos p ON v.produto_id = p.id
        WHERE date(v.data) = ?
    """, (hoje,))
    vendas = cursor.fetchall()
    conn.close()
    return vendas


# ---------------------------
# Listar vendas em um período
# ---------------------------
def listar_vendas_periodo(data_inicio, data_fim):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT v.id, p.nome, v.quantidade, v.total, v.data
        FROM vendas v
        JOIN produtos p ON v.produto_id = p.id
        WHERE date(v.data) BETWEEN ? AND ?
        ORDER BY v.data ASC
    """, (data_inicio, data_fim))
    vendas = cursor.fetchall()
    conn.close()
    return vendas
