
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()


def conectar():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


def cadastrar_produto(nome, saldo, minimo):
    nome = nome.strip()

    if not nome:
        raise ValueError("O nome do produto é obrigatório.")

    if len(nome) > 150:
        raise ValueError("O nome deve ter no máximo 150 caracteres.")

    if saldo < 0 or minimo < 0:
        raise ValueError("Saldo e mínimo não podem ser negativos.")

    con = conectar()
    cursor = None

    try:
        cursor = con.cursor()

        sql = """
            INSERT INTO produtos (nome, saldo, minimo)
            VALUES (%s, %s, %s)
        """

        cursor.execute(sql, (nome, saldo, minimo))
        con.commit()

    except Exception:
        con.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        con.close()


def listar_produtos():
    con = conectar()
    cursor = None

    try:
        cursor = con.cursor()

        cursor.execute("""
            SELECT id, nome, saldo, minimo
            FROM produtos
            ORDER BY nome
        """)

        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        con.close()


def registrar_movimento(produto_id, tipo, quantidade):

    if produto_id <= 0:
        raise ValueError("Produto inválido.")

    if tipo not in ("Entrada", "Saída"):
        raise ValueError("Tipo de movimentação inválido.")

    if quantidade <= 0:
        raise ValueError("A quantidade deve ser maior que zero.")

    con = conectar()
    cursor = None

    try:
        cursor = con.cursor()

        valor = quantidade if tipo == "Entrada" else -quantidade

        sql = """
            UPDATE produtos
            SET saldo = saldo + %s
            WHERE id = %s AND saldo + %s >= 0
        """

        cursor.execute(sql, (valor, produto_id, valor))

        if cursor.rowcount == 0:
            con.rollback()
            return False

        sql = """
            INSERT INTO movimentacoes
            (produto_id, tipo, quantidade)
            VALUES (%s, %s, %s)
        """

        cursor.execute(sql, (produto_id, tipo, quantidade))

        con.commit()
        return True

    except Exception:
        con.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        con.close()

def listar_movimentacoes():
    con = conectar()
    cursor = None

    try:
        cursor = con.cursor()

        cursor.execute("""
            SELECT
                m.id,
                p.nome,
                m.tipo,
                m.quantidade,
                m.data_movimento
            FROM movimentacoes m
            INNER JOIN produtos p
                ON m.produto_id = p.id
            ORDER BY m.data_movimento DESC
        """)

        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        con.close()
