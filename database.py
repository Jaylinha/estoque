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
    con = conectar()

    try:
        cursor = con.cursor()

        sql = """
            INSERT INTO produtos (nome, saldo, minimo)
            VALUES (%s, %s, %s)
        """

        cursor.execute(sql, (nome, saldo, minimo))
        con.commit()

    finally:
        cursor.close()
        con.close()


def listar_produtos():
    con = conectar()

    try:
        cursor = con.cursor()

        cursor.execute("SELECT * FROM produtos")

        return cursor.fetchall()

    finally:
        cursor.close()
        con.close()


def registrar_movimento(produto_id, tipo, quantidade):
    con = conectar()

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
        cursor.close()
        con.close()
