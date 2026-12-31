

from flask import Flask, request, redirect, render_template
from database import (
    cadastrar_produto,
    listar_produtos,
    registrar_movimento,
    listar_movimentacoes,
    contar_movimentacoes,
    obter_resumo_estoque,
    obter_resumo_movimentacoes,
    obter_movimentacoes_por_periodo
)

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def inicio():

    if request.method == "POST":
        f = request.form

        try:
            nome = f.get("nome", "")
            saldo = int(f.get("saldo", ""))
            minimo = int(f.get("minimo", ""))

            cadastrar_produto(nome, saldo, minimo)

            return redirect("/?sucesso=cadastro")

        except (ValueError, TypeError):
            return redirect("/?erro=dados")

    produtos = listar_produtos()

    total_produtos = len(produtos)

    total_unidades = sum(p[2] for p in produtos)

    baixo_estoque = sum(
        1 for p in produtos
        if 0 < p[2] <= p[3]
    )

    indisponiveis = sum(
        1 for p in produtos
        if p[2] == 0
    )

    return render_template(
        "index.html",
        produtos=produtos,
        total_produtos=total_produtos,
        total_unidades=total_unidades,
        baixo_estoque=baixo_estoque,
        indisponiveis=indisponiveis
    )



@app.route("/movimento", methods=["POST"])
def movimento():

    f = request.form

    try:
        produto_id = int(f.get("id", ""))
        quantidade = int(f.get("quantidade", ""))
        tipo = f.get("tipo", "")

        sucesso = registrar_movimento(
            produto_id,
            tipo,
            quantidade
        )

        if sucesso:
            return redirect("/?sucesso=movimento")

        return redirect("/?erro=saldo")

    except (ValueError, TypeError):
        return redirect("/?erro=dados")


@app.route("/movimentacoes")
def historico_movimentacoes():
    pagina = request.args.get("pagina", 1, type=int)

    if pagina < 1:
        pagina = 1

    limite = 10
    offset = (pagina - 1) * limite

    produto_id = request.args.get("produto_id", type=int)
    tipo = request.args.get("tipo")
    data_inicio = request.args.get("data_inicio")
    data_fim = request.args.get("data_fim")

    if tipo not in ("Entrada", "Saída"):
        tipo = None

    movimentacoes = listar_movimentacoes(
        produto_id=produto_id,
        tipo=tipo,
        data_inicio=data_inicio,
        data_fim=data_fim,
        limite=limite,
        offset=offset
    )
    total_movimentacoes = contar_movimentacoes(
        produto_id=produto_id,
        tipo=tipo,
        data_inicio=data_inicio,
        data_fim=data_fim
    )

    total_paginas = (total_movimentacoes + limite - 1) // limite

    produtos = listar_produtos()

    return render_template(
        "movimentacoes.html",
        movimentacoes=movimentacoes,
        produtos=produtos,
        filtro_produto=produto_id,
        filtro_tipo=tipo,
        filtro_inicio=data_inicio,
        filtro_fim=data_fim,
        pagina=pagina,
        total_paginas=total_paginas,
        total_movimentacoes=total_movimentacoes
    )

@app.route("/relatorios")
def relatorios():

    # Resumo do estoque
    resumo = obter_resumo_estoque()

    total_produtos = resumo[0]
    total_unidades = resumo[1]
    baixo_estoque = resumo[2] or 0
    indisponiveis = resumo[3] or 0

    # Filtros de período
    data_inicio = request.args.get("data_inicio")
    data_fim = request.args.get("data_fim")

    # Resumo das movimentações
    movimentacoes = obter_resumo_movimentacoes(
        data_inicio=data_inicio,
        data_fim=data_fim
    )
    # Dados para o gráfico de evolução
    dados_grafico = obter_movimentacoes_por_periodo(
        data_inicio=data_inicio,
        data_fim=data_fim
    )

    total_entradas = movimentacoes[0]
    total_saidas = movimentacoes[1]
    saldo_movimentacoes = total_entradas - total_saidas

    return render_template(
        "relatorios.html",
        total_produtos=total_produtos,
        total_unidades=total_unidades,
        baixo_estoque=baixo_estoque,
        indisponiveis=indisponiveis,
        total_entradas=total_entradas,
        total_saidas=total_saidas,
        saldo_movimentacoes=saldo_movimentacoes,
        filtro_inicio=data_inicio,
        filtro_fim=data_fim,
        dados_grafico = dados_grafico
    )

if __name__ == "__main__":
    app.run(debug=True)
