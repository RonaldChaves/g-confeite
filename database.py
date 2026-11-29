import sqlite3
from models import Insumo, ItemFichaTecnica, Produto

DB_NAME = "gconfeite.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Cria as tabelas se não existirem e insere dados fictícios iniciais."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS insumos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            unidade_compra TEXT NOT NULL,
            quantidade_embalagem REAL NOT NULL,
            preco_pago REAL NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            categoria TEXT NOT NULL,
            rendimento INTEGER NOT NULL,
            percentual_custos_indiretos REAL NOT NULL DEFAULT 0,
            preco_venda REAL NOT NULL DEFAULT 0
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS itens_ficha_tecnica (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id INTEGER NOT NULL,
            insumo_id INTEGER NOT NULL,
            quantidade_usada REAL NOT NULL,
            FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE CASCADE,
            FOREIGN KEY (insumo_id) REFERENCES insumos(id) ON DELETE RESTRICT
        );
    """)

    # Popula apenas com dados fictícios caso o banco esteja vazio (Seção 1.6 do projeto)
    qtd_insumos = cursor.execute("SELECT COUNT(*) FROM insumos").fetchone()[0]
    if qtd_insumos == 0:
        insumos_ficticios = [
            ("Farinha de Trigo (Teste)", "kg", 1.0, 5.80),
            ("Leite Condensado (Teste)", "g", 395.0, 6.90),
            ("Ovos (Teste)", "un", 12.0, 10.00),
            ("Chocolate em Pó 50% (Teste)", "g", 200.0, 12.00),
            ("Manteiga sem Sal (Teste)", "g", 200.0, 11.50),
        ]
        cursor.executemany(
            "INSERT INTO insumos (nome, unidade_compra, quantidade_embalagem, preco_pago) VALUES (?, ?, ?, ?)",
            insumos_ficticios,
        )

        # Produto fictício de exemplo
        cursor.execute(
            "INSERT INTO produtos (nome, categoria, rendimento, percentual_custos_indiretos, preco_venda) VALUES (?, ?, ?, ?, ?)",
            ("Bolo de Chocolate (Exemplo Fictício)", "Bolo", 1, 15.0, 35.00),
        )
        prod_id = cursor.lastrowid

        itens_ficticios = [
            (prod_id, 1, 300.0),  # 300g Farinha
            (prod_id, 3, 3.0),    # 3 Ovos
            (prod_id, 4, 100.0),  # 100g Chocolate
            (prod_id, 5, 100.0),  # 100g Manteiga
        ]
        cursor.executemany(
            "INSERT INTO itens_ficha_tecnica (produto_id, insumo_id, quantidade_usada) VALUES (?, ?, ?)",
            itens_ficticios,
        )

    conn.commit()
    conn.close()


# --- CRUD DE INSUMOS ---

def listar_insumos():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM insumos ORDER BY nome ASC").fetchall()
    conn.close()
    return [
        Insumo(r["id"], r["nome"], r["unidade_compra"], r["quantidade_embalagem"], r["preco_pago"])
        for r in rows
    ]


def buscar_insumo_por_id(insumo_id):
    conn = get_connection()
    r = conn.execute("SELECT * FROM insumos WHERE id = ?", (insumo_id,)).fetchone()
    conn.close()
    if r:
        return Insumo(r["id"], r["nome"], r["unidade_compra"], r["quantidade_embalagem"], r["preco_pago"])
    return None


def criar_insumo(nome, unidade_compra, quantidade_embalagem, preco_pago):
    conn = get_connection()
    conn.execute(
        "INSERT INTO insumos (nome, unidade_compra, quantidade_embalagem, preco_pago) VALUES (?, ?, ?, ?)",
        (nome, unidade_compra, quantidade_embalagem, preco_pago),
    )
    conn.commit()
    conn.close()


def atualizar_insumo(insumo_id, nome, unidade_compra, quantidade_embalagem, preco_pago):
    conn = get_connection()
    conn.execute(
        """
        UPDATE insumos
        SET nome = ?, unidade_compra = ?, quantidade_embalagem = ?, preco_pago = ?
        WHERE id = ?
        """,
        (nome, unidade_compra, quantidade_embalagem, preco_pago, insumo_id),
    )
    conn.commit()
    conn.close()


def excluir_insumo(insumo_id):
    """Exclui o insumo se ele não estiver vinculado a nenhuma ficha técnica."""
    conn = get_connection()
    uso = conn.execute(
        "SELECT COUNT(*) FROM itens_ficha_tecnica WHERE insumo_id = ?", (insumo_id,)
    ).fetchone()[0]
    if uso > 0:
        conn.close()
        return False, "Este insumo está sendo usado em uma ou mais fichas técnicas e não pode ser excluído."

    conn.execute("DELETE FROM insumos WHERE id = ?", (insumo_id,))
    conn.commit()
    conn.close()
    return True, "Insumo excluído com sucesso."


# --- CRUD INICIAL DE PRODUTOS E FICHAS TÉCNICAS ---

def listar_produtos():
    conn = get_connection()
    prod_rows = conn.execute("SELECT * FROM produtos ORDER BY nome ASC").fetchall()
    produtos = []

    for pr in prod_rows:
        item_rows = conn.execute(
            """
            SELECT ift.id AS item_id, ift.quantidade_usada,
                   i.id AS insumo_id, i.nome, i.unidade_compra, i.quantidade_embalagem, i.preco_pago
            FROM itens_ficha_tecnica ift
            JOIN insumos i ON i.id = ift.insumo_id
            WHERE ift.produto_id = ?
            """,
            (pr["id"],),
        ).fetchall()

        itens = []
        for ir in item_rows:
            insumo = Insumo(
                ir["insumo_id"], ir["nome"], ir["unidade_compra"], ir["quantidade_embalagem"], ir["preco_pago"]
            )
            itens.append(ItemFichaTecnica(ir["item_id"], insumo, ir["quantidade_usada"]))

        produtos.append(
            Produto(
                pr["id"],
                pr["nome"],
                pr["categoria"],
                pr["rendimento"],
                pr["percentual_custos_indiretos"],
                pr["preco_venda"],
                itens,
            )
        )

    conn.close()
    return produtos


def criar_produto_com_ficha(nome, categoria, rendimento, percentual_custos_indiretos, preco_venda, itens_ids, itens_qtds):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO produtos (nome, categoria, rendimento, percentual_custos_indiretos, preco_venda)
        VALUES (?, ?, ?, ?, ?)
        """,
        (nome, categoria, rendimento, percentual_custos_indiretos, preco_venda),
    )
    produto_id = cursor.lastrowid

    for insumo_id, qtd in zip(itens_ids, itens_qtds):
        if insumo_id and qtd > 0:
            cursor.execute(
                "INSERT INTO itens_ficha_tecnica (produto_id, insumo_id, quantidade_usada) VALUES (?, ?, ?)",
                (produto_id, int(insumo_id), float(qtd)),
            )

    conn.commit()
    conn.close()


def excluir_produto(produto_id):
    conn = get_connection()
    conn.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
    conn.commit()
    conn.close()