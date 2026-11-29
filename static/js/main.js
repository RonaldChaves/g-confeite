// Confirmação antes de excluir registros
function confirmarExclusao(nomeItem) {
    return confirm(`Tem certeza que deseja excluir "${nomeItem}"?`);
}

// Prévia dinâmica do custo por unidade base na tela de Insumos
document.addEventListener("DOMContentLoaded", () => {
    const campoUnidade = document.getElementById("unidade_compra");
    const campoQtd = document.getElementById("quantidade_embalagem");
    const campoPreco = document.getElementById("preco_pago");
    const boxPrevia = document.getElementById("previa-custo-insumo");
    const textoPrevia = document.getElementById("previa-custo-texto");

    function atualizarPrevia() {
        if (!campoUnidade || !campoQtd || !campoPreco) return;

        const qtd = parseFloat(campoQtd.value.replace(",", "."));
        const preco = parseFloat(campoPreco.value.replace(",", "."));
        const un = campoUnidade.value;

        if (!isNaN(qtd) && qtd > 0 && !isNaN(preco) && preco > 0) {
            let fator = 1;
            let unBase = un;
            if (un === "kg") { fator = 1000; unBase = "g"; }
            if (un === "L") { fator = 1000; unBase = "ml"; }

            const custoBase = preco / (qtd * fator);
            textoPrevia.textContent = `R$ ${custoBase.toFixed(4).replace(".", ",")} por 1 ${unBase}`;
            boxPrevia.classList.remove("hidden");
        } else {
            boxPrevia.classList.add("hidden");
        }
    }

    if (campoQtd && campoPreco && campoUnidade) {
        campoQtd.addEventListener("input", atualizarPrevia);
        campoPreco.addEventListener("input", atualizarPrevia);
        campoUnidade.addEventListener("change", atualizarPrevia);
        atualizarPrevia();
    }
});

// Adicionar e remover linhas de ingredientes na Ficha Técnica
function adicionarLinhaInsumo() {
    const container = document.getElementById("lista-itens-ficha");
    const primeiraLinha = container.querySelector(".item-ficha-row");
    if (!primeiraLinha) return;

    const novaLinha = primeiraLinha.cloneNode(true);
    novaLinha.querySelector("input").value = "";
    container.appendChild(novaLinha);
}

function removerLinhaInsumo(botao) {
    const container = document.getElementById("lista-itens-ficha");
    const linhas = container.querySelectorAll(".item-ficha-row");
    if (linhas.length > 1) {
        botao.closest(".item-ficha-row").remove();
    } else {
        alert("A ficha técnica precisa de pelo menos 1 insumo.");
    }
}