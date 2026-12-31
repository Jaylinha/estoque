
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


def listar_movimentacoes(
    produto_id=None,
    tipo=None,
    data_inicio=None,
    data_fim=None,
    limite=10,
    offset=0
):
    con = conectar()
    cursor = None

    try:
        cursor = con.cursor()

        sql = """
            SELECT
                m.id,
                p.nome,
                m.tipo,
                m.quantidade,
                m.data_movimento
            FROM movimentacoes m
            INNER JOIN produtos p
                ON m.produto_id = p.id
            WHERE 1=1
        """

        parametros = []

        if produto_id:
            sql += " AND m.produto_id = %s"
            parametros.append(produto_id)

        if tipo:
            sql += " AND m.tipo = %s"
            parametros.append(tipo)

        if data_inicio:
            sql += " AND m.data_movimento >= %s"
            parametros.append(data_inicio)

        if data_fim:
            sql += " AND m.data_movimento < %s"
            parametros.append(data_fim)

        sql += " ORDER BY m.data_movimento DESC LIMIT %s OFFSET %s"

        parametros.extend([limite, offset])

        cursor.execute(sql, parametros)

        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        con.close()

def contar_movimentacoes(produto_id=None, tipo=None, data_inicio=None, data_fim=None):
    con = conectar()
    cursor = None

    try:
        cursor = con.cursor()

        sql = """
            SELECT COUNT(*)
            FROM movimentacoes m
            WHERE 1=1
        """

        parametros = []

        if produto_id:
            sql += " AND m.produto_id = %s"
            parametros.append(produto_id)

        if tipo:
            sql += " AND m.tipo = %s"
            parametros.append(tipo)

        if data_inicio:
            sql += " AND m.data_movimento >= %s"
            parametros.append(data_inicio)

        if data_fim:
            sql += " AND m.data_movimento < DATE_ADD(%s, INTERVAL 1 DAY)"
            parametros.append(data_fim)

        cursor.execute(sql, parametros)

        return cursor.fetchone()[0]

    finally:
        if cursor is not None:
            cursor.close()
        con.close()

def obter_resumo_estoque():

    con = conectar()
    cursor = None

    try:
        cursor = con.cursor()

        sql = """
            SELECT
                COUNT(*),
                COALESCE(SUM(saldo), 0),

                SUM(
                    CASE
                        WHEN saldo > 0 AND saldo <= minimo
                        THEN 1 ELSE 0
                    END
                ),

                SUM(
                    CASE
                        WHEN saldo = 0
                        THEN 1 ELSE 0
                    END
                )

            FROM produtos
        """

        cursor.execute(sql)

        return cursor.fetchone()

    finally:
        if cursor is not None:
            cursor.close()
        con.close()

def obter_resumo_movimentacoes(data_inicio=None, data_fim=None):

    con = conectar()
    cursor = None

    try:
        cursor = con.cursor()

        sql = """
            SELECT
                COALESCE(
                    SUM(CASE
                        WHEN tipo = 'Entrada' THEN quantidade
                        ELSE 0
                    END), 0
                ),

                COALESCE(
                    SUM(CASE
                        WHEN tipo = 'Saída' THEN quantidade
                        ELSE 0
                    END), 0
                )

            FROM movimentacoes
            WHERE 1=1
        """

        parametros = []

        if data_inicio:
            sql += " AND data_movimento >= %s"
            parametros.append(data_inicio)

        if data_fim:
            sql += " AND data_movimento < DATE_ADD(%s, INTERVAL 1 DAY)"
            parametros.append(data_fim)

        cursor.execute(sql, parametros)

        return cursor.fetchone()

    finally:
        if cursor is not None:
            cursor.close()
        con.close()

def obter_movimentacoes_por_periodo(data_inicio=None, data_fim=None):

    con = conectar()
    cursor = None

    try:
        cursor = con.cursor()

        sql = """
            SELECT
                DATE(data_movimento) AS data,

                COALESCE(
                    SUM(CASE
                        WHEN tipo = 'Entrada' THEN quantidade
                        ELSE 0
                    END), 0
                ) AS entradas,

                COALESCE(
                    SUM(CASE
                        WHEN tipo = 'Saída' THEN quantidade
                        ELSE 0
                    END), 0
                ) AS saidas

            FROM movimentacoes
            WHERE 1=1
        """

        parametros = []

        if data_inicio:
            sql += " AND data_movimento >= %s"
            parametros.append(data_inicio)

        if data_fim:
            sql += " AND data_movimento < DATE_ADD(%s, INTERVAL 1 DAY)"
            parametros.append(data_fim)

        sql += """
            GROUP BY DATE(data_movimento)
            ORDER BY data
        """

        cursor.execute(sql, parametros)

        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        con.close()