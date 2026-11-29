# G-confeite

Sistema de gestão simplificado (mini-ERP) voltado para confeiteiros e pequenos produtores artesanais, focado no controle de insumos, montagem de fichas técnicas (receitas), atualização automática de custos e cálculo de margem de lucro.

> **Aviso Ético:** Este sistema é um protótipo acadêmico. Em conformidade com as diretrizes da disciplina, **todos os dados pré-cadastrados e utilizados nos testes são exclusivamente fictícios**.

---

## Contexto Acadêmico

* **Instituição:** Universidade Federal de Ouro Preto (UFOP) — ICEA / DECSI
* **Disciplina:** CSI485 — Engenharia de Software I (2026/2)
* **Etapa Atual:** Etapa 3 — Modelagem UML e Incremento 1 do MVP
* **Cliente Principal:** Márcia Simone (confeiteira autônoma e feirante)
* **Cliente Secundário/Reserva:** Margarete (artesã e feirante)

### Equipe
* **Ronald Chaves Oliveira** — Matrícula: `24.2.8085`
* **Arthur Franco Correa** — Matrícula: `24.1.8082`

---

## Funcionalidades (Incremento 1)

Nesta primeira entrega incremental, o sistema implementa o núcleo de precificação e rastreabilidade de custos:

* **CRUD de Insumos (`UC01` / `RF01` / `RNF02`):**
  * Cadastro, listagem, edição e exclusão de ingredientes/matérias-primas.
  * Conversão automática das unidades de compra (`kg → g`, `L → ml`, `un → un`) para cálculo do custo unitário base.
  * Bloqueio de exclusão caso o insumo esteja vinculado a alguma ficha técnica ativa.
* **Cadastro e Listagem de Fichas Técnicas (`UC02` / `RF02` / `RF03`):**
  * Criação de produtos (bolos, pães, biscoitos, artesanato) associando múltiplos insumos e quantidades fracionadas.
  * Inclusão de rendimento (unidades produzidas) e percentual de custos indiretos (gás, energia, embalagens).
  * Cálculo automático do **Custo Total**, **Custo Unitário**, **Lucro (R$)** e **Margem de Lucro (%)**.
* **Atualização Automática em Cascata (`RF04`):**
  * Ao editar o preço de um insumo, todas as fichas técnicas que o utilizam recalculam seus custos e margens automaticamente.

### Próximas Entregas (Planejado para o Incremento 2 — Etapa 4)
* Simulador interativo de preço de venda sugerido a partir da margem desejada (`UC03` / `RF05`) com alerta visual de prejuízo.
* Edição de fichas técnicas existentes.
* Registro simples de vendas e painel de resumo financeiro mensal (`UC04` / `RF06`).
* Testes de Aceitação (`Template 21`) e Termo de Aceitação com a cliente (`Template 22`).

---

## Tecnologias e Arquitetura (Reuso)

O sistema adota **Programação Orientada a Objetos (POO)** no backend para manter rastreabilidade direta com o Diagrama de Classes UML (`Insumo`, `ItemFichaTecnica` e `Produto`):

* **Linguagem:** Python 3
* **Framework Web:** Flask `3.1.0`
* **Banco de Dados:** SQLite 3 (embutido no Python, sem necessidade de servidor externo)
* **Frontend:** HTML5, Jinja2, Tailwind CSS (via CDN) e JavaScript (Vanilla)

---

## Estrutura do Projeto

```text
g-confeite/
├── .gitignore              # Ignora ambiente virtual, cache Python e banco local (.db)
├── README.md               # Documentação do repositório
├── requirements.txt        # Dependências do projeto (Flask)
├── app.py                  # Rotas Flask, filtros monetários e controladores
├── models.py               # Classes POO (Insumo, ItemFichaTecnica, Produto)
├── database.py             # Conexão SQLite, criação de tabelas, CRUD e seed fictício
├── static/
│   └── js/
│       └── main.js         # Prévia dinâmica de custos e linhas de ingredientes
└── templates/
    ├── base.html           # Layout base com Tailwind CSS e barra de navegação
    ├── insumos.html        # Tela de gerenciamento de insumos
    └── produtos.html       # Tela de cadastro e visualização de fichas técnicas
```

---

## Como Executar Localmente

### Pré-requisitos
* Python 3.10 ou superior instalado ([python.org](https://www.python.org/)).
* Git instalado.

### Passo a passo

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/RonaldChaves/g-confeite]
   cd g-confeite
   ```

2. **Crie e ative o ambiente virtual (`venv`):**
   * **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   * **Windows (CMD):**
     ```cmd
     python -m venv venv
     venv\Scripts\activate.bat
     ```
   * **Linux / macOS:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Inicie a aplicação:**
   ```bash
   python app.py
   ```

5. **Acesse no navegador:**
   Abra `http://127.0.0.1:5000` (na primeira execução, o arquivo `gconfeite.db` será criado automaticamente já populado com dados fictícios de exemplo).

---

## Roteiro Rápido de Teste (Fluxo do Incremento 1)

1. Na tela inicial (**Insumos**), observe os ingredientes fictícios já carregados (*Farinha de Trigo*, *Leite Condensado*, *Ovos*, etc.) e o custo por grama/unidade calculado automaticamente.
2. Cadastre um novo insumo (ex: `Açúcar Refinado (Teste)`, `1 kg`, `R$ 4,50`) e veja a prévia instantânea de `R$ 0,0045 por 1 g`.
3. Acesse a aba **Produtos e Fichas Técnicas** e confira os custos calculados do *Bolo de Chocolate (Exemplo Fictício)*.
4. Cadastre uma nova ficha técnica clicando em **+ Adicionar item** para combinar múltiplos insumos.
5. **Teste do Recálculo Automático (`RF04`):** volte em **Insumos**, clique em **Editar** na *Farinha de Trigo (Teste)*, altere o preço de `5,80` para `10,00` e salve. Retorne à aba **Produtos e Fichas Técnicas** e confirme que o Custo Total, Custo Unitário e Lucro do bolo foram atualizados automaticamente.

---

## Contato

* **Ronald Chaves Oliveira:** `[ronald.chaves@aluno.ufop.edu.br]`
* **Arthur Franco Correa:** `[arthur.correa@aluno.ufop.edu.br]`