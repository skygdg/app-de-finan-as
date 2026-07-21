import sqlite3
from datetime import datetime

DB_NAME = "financao.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS config (
            chave TEXT PRIMARY KEY,
            valor REAL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT,
            valor REAL,
            tipo TEXT,
            periodo TEXT,
            data_cadastro TEXT
        )
    """)
    # Garante que o saldo inicial exista
    cursor.execute("INSERT OR IGNORE INTO config (chave, valor) VALUES ('saldo_atual', 0.0)")
    conn.commit()
    conn.close()

def obter_saldo():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM config WHERE chave = 'saldo_atual'")
    res = cursor.fetchone()
    conn.close()
    return res[0] if res else 0.0

def atualizar_saldo_direto(novo_saldo):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE config SET valor = ? WHERE chave = 'saldo_atual'", (novo_saldo,))
    conn.commit()
    conn.close()

def adicionar_transacao(descricao, valor, tipo, periodo):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 1. Insere a nova movimentação
    data_atual = datetime.now().strftime("%d/%m/%Y")
    cursor.execute("""
        INSERT INTO transacoes (descricao, valor, tipo, periodo, data_cadastro)
        VALUES (?, ?, ?, ?, ?)
    """, (descricao, valor, tipo, periodo, data_atual))
    
    # 2. ATUALIZAÇÃO AUTOMÁTICA DO SALDO
    cursor.execute("SELECT valor FROM config WHERE chave = 'saldo_atual'")
    saldo_atual = cursor.fetchone()[0]
    
    if tipo == "Receita":
        novo_saldo = saldo_atual + valor
    else:
        novo_saldo = saldo_atual - valor
        
    cursor.execute("UPDATE config SET valor = ? WHERE chave = 'saldo_atual'", (novo_saldo,))
    
    conn.commit()
    conn.close()

def listar_transacoes(filtro="Todas"):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if filtro == "Receitas":
        cursor.execute("SELECT descricao, valor, tipo, periodo, data_cadastro FROM transacoes WHERE tipo = 'Receita' ORDER BY id DESC")
    elif filtro == "Despesas":
        cursor.execute("SELECT descricao, valor, tipo, periodo, data_cadastro FROM transacoes WHERE tipo = 'Despesa' ORDER BY id DESC")
    else:
        cursor.execute("SELECT descricao, valor, tipo, periodo, data_cadastro FROM transacoes ORDER BY id DESC")
        
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {"descricao": r[0], "valor": r[1], "tipo": r[2], "periodo": r[3], "data": r[4]}
        for r in rows
    ]