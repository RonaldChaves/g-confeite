from flask import Flask, render_template, request, redirect, url_for, flash
import database as db

app = Flask(__name__)
app.secret_key = "chave-academica-gconfeite"


def parse_float(valor_str, padrao=0.0):
    """Aceita tanto vírgula quanto ponto nos campos numéricos (ex: 6,50 ou 6.50)."""
    if not valor_str:
        return padrao
    try:
        return float(str(valor_str).strip().replace(",", "."))
    except ValueError:
        return padrao


@app.template_filter("brl")
def formatar_brl(valor):
    """Formata valores monetários no padrão brasileiro R$ 0,00 (RNF02)."""
    try:
        return f"R$ {float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError):
        return "R$ 0,00"


@app.route("/")
def index():
    return redirect(url_for("pagina_insumos"))


# --- ROTAS DE INSUMOS (UC01 / RF01 / RF04) ---

@app.route("/insumos")
def pagina_insumos():
    insumos = db.listar_insumos()
    editar_id = request.args.get("editar", type=int)
    insumo_edicao = db.buscar_insumo_por_id(editar_id) if editar_id else None
    return render_template("insumos.html", insumos=insumos, insumo_edicao=insumo_edicao)


@app.route("/insumos/salvar", methods=["POST"])
def salvar_insumo():
    insumo_id = request.form.get("insumo_id", type=int)
    nome = request.form.get("nome", "").strip()
    unidade_compra = request.form.get("unidade_compra", "kg")
    quantidade_embalagem = parse_float(request.form.get("quantidade_embalagem"))
    preco_pago = parse_float(request.form.get("preco_pago"))

    if not nome or quantidade_embalagem <= 0 or preco_pago <= 0:
        flash("Preencha o nome e informe quantidade e preço maiores que zero.", "erro")
        return redirect(url_for("pagina_insumos"))

    if insumo_id:
        db.atualizar_insumo(insumo_id, nome, unidade_compra, quantidade_embalagem, preco_pago)
        flash(f"Insumo '{nome}' atualizado! Todas as receitas vinculadas foram recalculadas.", "sucesso")
    else:
        db.criar_insumo(nome, unidade_compra, quantidade_embalagem, preco_pago)
        flash(f"Insumo '{nome}' cadastrado com sucesso.", "sucesso")

    return redirect(url_for("pagina_insumos"))


@app.route("/insumos/excluir/<int:insumo_id>", methods=["POST"])
def excluir_insumo(insumo_id):
    sucesso, mensagem = db.excluir_insumo(insumo_id)
    flash(mensagem, "sucesso" if sucesso else "erro")
    return redirect(url_for("pagina_insumos"))


# --- ROTAS DE PRODUTOS / FICHA TÉCNICA (UC02 / RF02 / RF03) ---

@app.route("/produtos")
def pagina_produtos():
    produtos = db.listar_produtos()
    insumos = db.listar_insumos()
    return render_template("produtos.html", produtos=produtos, insumos=insumos)


@app.route("/produtos/salvar", methods=["POST"])
def salvar_produto():
    nome = request.form.get("nome", "").strip()
    categoria = request.form.get("categoria", "Bolo")
    rendimento = request.form.get("rendimento", type=int) or 1
    percentual_custos = parse_float(request.form.get("percentual_custos_indiretos"), 0.0)
    preco_venda = parse_float(request.form.get("preco_venda"), 0.0)

    insumos_ids = request.form.getlist("insumo_id[]")
    quantidades_raw = request.form.getlist("quantidade_usada[]")
    quantidades = [parse_float(q) for q in quantidades_raw]

    if not nome or rendimento < 1 or not insumos_ids:
        flash("Informe o nome do produto, rendimento mínimo de 1 e pelo menos 1 insumo.", "erro")
        return redirect(url_for("pagina_produtos"))

    db.criar_produto_com_ficha(
        nome, categoria, rendimento, percentual_custos, preco_venda, insumos_ids, quantidades
    )
    flash(f"Ficha técnica de '{nome}' salva com sucesso!", "sucesso")
    return redirect(url_for("pagina_produtos"))


@app.route("/produtos/excluir/<int:produto_id>", methods=["POST"])
def excluir_produto(produto_id):
    db.excluir_produto(produto_id)
    flash("Produto removido com sucesso.", "sucesso")
    return redirect(url_for("pagina_produtos"))


if __name__ == "__main__":
    db.init_db()
    app.run(debug=True)