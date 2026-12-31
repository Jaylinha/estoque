
from flask import Flask, request, redirect, render_template_string
from database import (
    cadastrar_produto,
    listar_produtos,
    registrar_movimento
)

app = Flask(__name__)

PAGINA = """
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<h1>Meu estoque</h1>

<form method="post">
    <input name="nome" placeholder="Produto" required>
    <input name="saldo" type="number" min="0"
           placeholder="Saldo" required>
    <input name="minimo" type="number" min="0"
           placeholder="Mínimo" required>
    <button>Cadastrar</button>
</form>

<form method="post" action="/movimento">

    <select name="id" required>
        {% for id, nome, saldo, minimo in produtos %}
        <option value="{{ id }}">{{ nome }}</option>
        {% endfor %}
    </select>

    <select name="tipo">
        <option>Entrada</option>
        <option>Saída</option>
    </select>

    <input name="quantidade" type="number"
           min="1" placeholder="Quantidade" required>

    <button>Registrar</button>
</form>

{% if request.args.get('erro') %}
<p style="color:red">Saldo insuficiente.</p>
{% endif %}

<table border="1" cellpadding="6">
    <tr>
        <th>Produto</th>
        <th>Saldo</th>
        <th>Mínimo</th>
        <th>Situação</th>
    </tr>

    {% for id, nome, saldo, minimo in produtos %}
    <tr>
        <td>{{ nome }}</td>
        <td>{{ saldo }}</td>
        <td>{{ minimo }}</td>

        <td>
            {% if saldo == 0 %}
                Indisponível
            {% elif saldo <= minimo %}
                Repor
            {% else %}
                Disponível
            {% endif %}
        </td>
    </tr>
    {% endfor %}
</table>
"""


@app.route("/", methods=["GET", "POST"])
def inicio():

    if request.method == "POST":

        f = request.form

        cadastrar_produto(
            f["nome"],
            int(f["saldo"]),
            int(f["minimo"])
        )

        return redirect("/")

    produtos = listar_produtos()

    return render_template_string(
        PAGINA,
        produtos=produtos
    )


@app.route("/movimento", methods=["POST"])
def movimento():

    f = request.form

    sucesso = registrar_movimento(
        int(f["id"]),
        f["tipo"],
        int(f["quantidade"])
    )

    return redirect("/" if sucesso else "/?erro=1")


if __name__ == "__main__":
    app.run(debug=True)
