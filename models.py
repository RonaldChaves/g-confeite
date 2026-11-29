class Insumo:
    """Representa um ingrediente ou matéria-prima comprada pelo produtor."""

    def __init__(self, id, nome, unidade_compra, quantidade_embalagem, preco_pago):
        self.id = id
        self.nome = nome
        self.unidade_compra = unidade_compra  # 'kg', 'g', 'L', 'ml', 'un'
        self.quantidade_embalagem = float(quantidade_embalagem)
        self.preco_pago = float(preco_pago)

    def unidade_base(self):
        """Retorna a unidade fracionada usada nas receitas."""
        if self.unidade_compra in ('kg', 'g'):
            return 'g'
        if self.unidade_compra in ('L', 'ml'):
            return 'ml'
        return 'un'

    def quantidade_em_unidade_base(self):
        """Converte kg -> g e L -> ml (RNF02)."""
        if self.unidade_compra in ('kg', 'L'):
            return self.quantidade_embalagem * 1000.0
        return self.quantidade_embalagem

    def calcular_custo_base_unitario(self):
        """Calcula o custo por 1 g, 1 ml ou 1 unidade."""
        qtd_base = self.quantidade_em_unidade_base()
        if qtd_base <= 0:
            return 0.0
        return self.preco_pago / qtd_base


class ItemFichaTecnica:
    """Associa um Insumo e sua quantidade usada a um Produto."""

    def __init__(self, id, insumo, quantidade_usada):
        self.id = id
        self.insumo = insumo  # Objeto da classe Insumo
        self.quantidade_usada = float(quantidade_usada)  # Sempre na unidade_base (g, ml, un)

    def calcular_custo_item(self):
        """Calcula o custo proporcional deste insumo na receita."""
        return self.quantidade_usada * self.insumo.calcular_custo_base_unitario()


class Produto:
    """Representa um produto final (bolo, pão, biscoito) e sua ficha técnica."""

    def __init__(self, id, nome, categoria, rendimento, percentual_custos_indiretos, preco_venda, itens=None):
        self.id = id
        self.nome = nome
        self.categoria = categoria
        self.rendimento = int(rendimento)
        self.percentual_custos_indiretos = float(percentual_custos_indiretos)
        self.preco_venda = float(preco_venda)
        self.itens = itens if itens is not None else []  # Lista de ItemFichaTecnica

    def calcular_custo_insumos(self):
        """Soma o custo proporcional de todos os insumos da ficha técnica."""
        return sum(item.calcular_custo_item() for item in self.itens)

    def calcular_custo_total(self):
        """Aplica a porcentagem de custos indiretos (gás, energia, embalagem) sobre os insumos."""
        custo_insumos = self.calcular_custo_insumos()
        return custo_insumos * (1.0 + self.percentual_custos_indiretos / 100.0)

    def calcular_custo_unitario(self):
        """Divide o custo total pelo rendimento da receita."""
        if self.rendimento <= 0:
            return 0.0
        return self.calcular_custo_total() / self.rendimento

    def calcular_lucro_unitario(self):
        """Lucro em R$ por unidade vendida."""
        return self.preco_venda - self.calcular_custo_unitario()

    def calcular_margem_lucro_percentual(self):
        """Margem de lucro percentual sobre o preço de venda."""
        if self.preco_venda <= 0:
            return 0.0
        return (self.calcular_lucro_unitario() / self.preco_venda) * 100.0