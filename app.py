import sqlite3
from contextlib import closing
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

def banco(sql, dados=()):
    with closing(sqlite3.connect("estoque.db")) as con, con:
        return con.execute(sql, dados).fetchall()

banco("""CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY, nome TEXT, saldo INTEGER, minimo INTEGER)""")

PAGINA = """
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<h1>Meu estoque</h1>
<form method="post">
  <input name="nome" placeholder="Produto" required>
  <input name="saldo" type="number" min="0" placeholder="Saldo" required>
  <input name="minimo" type="number" min="0" placeholder="Mínimo" required>
  <button>Cadastrar</button>
</form>

<form method="post" action="/movimento">
  <select name="id">
    {% for id, nome, saldo, minimo in produtos %}
    <option value="{{ id }}">{{ nome }}</option>
    {% endfor %}
  </select>
  <select name="tipo">
    <option>Entrada</option>
    <option>Saída</option>
  </select>
  <input name="quantidade" type="number" min="1" placeholder="Quantidade" required>
  <button>Registrar</button>
</form>
{% if request.args.get('erro') %}<p style="color:red">Saldo insuficiente.</p>{% endif %}
<br>

<table border="1" cellpadding="6">
  <tr><th>Produto</th><th>Saldo</th><th>Mínimo</th><th>Situação</th></tr>
  {% for id, nome, saldo, minimo in produtos %}
  <tr>
    <td>{{ nome }}</td><td>{{ saldo }}</td><td>{{ minimo }}</td>
    <td>{% if saldo == 0 %}Indisponível{% elif saldo <= minimo %}Repor{% else %}Disponível{% endif %}</td>
  </tr>
  {% endfor %}
</table>
"""

@app.route("/", methods=["GET", "POST"])
def inicio():
    if request.method == "POST":
        f = request.form
        banco("INSERT INTO produtos (nome, saldo, minimo) VALUES (?, ?, ?)",
              (f["nome"], int(f["saldo"]), int(f["minimo"])))
        return redirect("/")
    return render_template_string(PAGINA, produtos=banco("SELECT * FROM produtos"))
@app.route("/movimento", methods=["POST"])
def movimento():
    f = request.form
    qtd = int(f["quantidade"])
    if f["tipo"] == "Saída":
        qtd = -qtd
    mudou = banco("UPDATE produtos SET saldo = saldo + ? WHERE id = ? AND saldo + ? >= 0 RETURNING id",
                  (qtd, f["id"], qtd))
    return redirect("/" if mudou else "/?erro=1")
if __name__ == "__main__":
    app.run(debug=True)