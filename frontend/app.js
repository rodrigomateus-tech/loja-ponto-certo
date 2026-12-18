/* ==========================================
   LOJA PONTO CERTO
   Frontend em JavaScript puro integrado à API FastAPI,
   com suporte a modo demonstração estático no navegador.
   Desenvolvido por Rodrigo Mateus, com auxílio do Professor Possidônio
   da Firjan/Senai Maracanã.
========================================== */

const formatadorMoeda = new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
});

const LIMITE_ESTOQUE_BAIXO = 5;
const CHAVE_STORAGE_DEMO = "loja_ponto_certo_demo_v1";

const modoDemoLocal =
    Boolean(window.MODO_DEMO_ESTATICO) ||
    window.location.protocol === "file:" ||
    new URLSearchParams(window.location.search).get("demo") === "1";

// Elementos principais
const statusApi = document.querySelector("#status-api");
const statusTexto = statusApi.querySelector(".status-texto");
const botaoRestaurarDemo = document.querySelector("#restaurar-demo");

const formProduto = document.querySelector("#form-produto");
const botaoSalvar = document.querySelector("#salvar");
const botaoCancelar = document.querySelector("#cancelar");
const tituloForm = document.querySelector("#titulo-form");
const subtituloForm = document.querySelector("#subtitulo-form");

const campoCodigo = document.querySelector("#codigo");
const campoNome = document.querySelector("#nome");
const campoPreco = document.querySelector("#preco");
const campoQuantidade = document.querySelector("#quantidade");
const campoCategoria = document.querySelector("#categoria_codigo");

const formCategoria = document.querySelector("#form-categoria");
const campoCatCodigo = document.querySelector("#cat-codigo");
const campoCatNome = document.querySelector("#cat-nome");
const botaoSalvarCategoria = document.querySelector("#salvar-categoria");
const listaCategorias = document.querySelector("#lista-categorias");

const filtroBusca = document.querySelector("#filtro-busca");
const filtroCategoria = document.querySelector("#filtro-categoria");
const filtroEstoqueBaixo = document.querySelector("#filtro-estoque-baixo");
const botaoLimparFiltros = document.querySelector("#limpar-filtros");
const botaoAtualizar = document.querySelector("#atualizar");

const corpoTabela = document.querySelector("#corpo-produtos");
const mensagem = document.querySelector("#mensagem");

const resumoProdutos = document.querySelector("#resumo-produtos");
const resumoUnidades = document.querySelector("#resumo-unidades");
const resumoValor = document.querySelector("#resumo-valor");
const resumoBaixo = document.querySelector("#resumo-baixo");

// Modais
const modalMovimentacao = document.querySelector("#modal-movimentacao");
const formMovimentacao = document.querySelector("#form-movimentacao");
const tituloMovimentacao = document.querySelector("#titulo-movimentacao");
const descricaoMovimentacao = document.querySelector("#descricao-movimentacao");
const campoQtdMovimentacao = document.querySelector("#qtd-movimentacao");
const cancelarMovimentacao = document.querySelector("#cancelar-movimentacao");
const confirmarMovimentacao = document.querySelector("#confirmar-movimentacao");

const modalExclusao = document.querySelector("#modal-exclusao");
const descricaoExclusao = document.querySelector("#descricao-exclusao");
const cancelarExclusao = document.querySelector("#cancelar-exclusao");
const confirmarExclusao = document.querySelector("#confirmar-exclusao");

// Estado da tela
let codigoEmEdicao = null;
let produtosAtuais = [];
let categoriasAtuais = [];
let movimentacaoPendente = null;
let acaoExclusaoPendente = null;
let timerBusca = null;
let modoDemoServidor = false;
let estadoDemoMemoria = null;


function criarDadosIniciaisDemo() {
    return {
        categorias: [
            { codigo: 1, nome: "Papelaria" },
            { codigo: 2, nome: "Informática" },
            { codigo: 3, nome: "Escritório" },
        ],
        produtos: [
            { codigo: 101, nome: "Caderno Universitário 200 Folhas", preco: 24.9, quantidade: 18, categoria_codigo: 1 },
            { codigo: 102, nome: "Caneta Esferográfica Azul (Cx. 12)", preco: 16.5, quantidade: 4, categoria_codigo: 1 },
            { codigo: 103, nome: "Resma Papel Sulfite A4 500 Folhas", preco: 29.9, quantidade: 12, categoria_codigo: 1 },
            { codigo: 201, nome: "Mouse Óptico USB", preco: 42.0, quantidade: 9, categoria_codigo: 2 },
            { codigo: 202, nome: "Teclado Padrão ABNT2", preco: 79.9, quantidade: 3, categoria_codigo: 2 },
            { codigo: 203, nome: "Pendrive 64GB USB 3.0", preco: 49.9, quantidade: 0, categoria_codigo: 2 },
            { codigo: 301, nome: "Grampeador Metálico 26/6", preco: 34.5, quantidade: 7, categoria_codigo: 3 },
            { codigo: 302, nome: "Organizador de Mesa Acrílico", preco: 38.0, quantidade: 2, categoria_codigo: 3 },
        ],
    };
}


function carregarEstadoDemo() {
    if (estadoDemoMemoria) {
        return estadoDemoMemoria;
    }
    try {
        const salvo = localStorage.getItem(CHAVE_STORAGE_DEMO);
        if (salvo) {
            const parsed = JSON.parse(salvo);
            if (Array.isArray(parsed.categorias) && Array.isArray(parsed.produtos)) {
                estadoDemoMemoria = parsed;
                return estadoDemoMemoria;
            }
        }
    } catch {
        // Segue apenas em memória caso o navegador bloqueie localStorage
    }
    estadoDemoMemoria = criarDadosIniciaisDemo();
    return estadoDemoMemoria;
}


function salvarEstadoDemo(estado) {
    estadoDemoMemoria = estado;
    try {
        localStorage.setItem(CHAVE_STORAGE_DEMO, JSON.stringify(estado));
    } catch {
        // Sem impacto no funcionamento da demo em memória
    }
}


function formatarProdutoDemo(item, categorias) {
    const categoria = categorias.find((c) => c.codigo === item.categoria_codigo);
    const preco = Math.round(Number(item.preco) * 100) / 100;
    const quantidade = Number(item.quantidade);
    return {
        codigo: Number(item.codigo),
        nome: item.nome,
        preco,
        quantidade,
        categoria: categoria ? categoria.nome : "Sem categoria",
        categoria_codigo: Number(item.categoria_codigo),
        estoque_baixo: quantidade <= LIMITE_ESTOQUE_BAIXO,
        valor_total: Math.round(preco * quantidade * 100) / 100,
    };
}


function solicitarDemoLocal(caminho, opcoes = {}) {
    const metodo = (opcoes.method || "GET").toUpperCase();
    const corpo = opcoes.body ? JSON.parse(opcoes.body) : null;
    const url = new URL(caminho, "http://demo.local");
    const rota = url.pathname;
    const estado = carregarEstadoDemo();

    if (rota === "/saude" && metodo === "GET") {
        return { status: "ok", sistema: "Ponto Certo", banco: "navegador", modo: "demo_local" };
    }

    if (rota === "/demo/resetar" && metodo === "POST") {
        salvarEstadoDemo(criarDadosIniciaisDemo());
        return { mensagem: "Dados de demonstração restaurados." };
    }

    if (rota === "/resumo" && metodo === "GET") {
        const lista = estado.produtos.map((p) => formatarProdutoDemo(p, estado.categorias));
        const valorTotal = lista.reduce((soma, p) => soma + p.valor_total, 0);
        return {
            total_produtos: lista.length,
            total_unidades: lista.reduce((soma, p) => soma + p.quantidade, 0),
            valor_total: Math.round(valorTotal * 100) / 100,
            produtos_estoque_baixo: lista.filter((p) => p.estoque_baixo).length,
        };
    }

    if (rota === "/categorias" && metodo === "GET") {
        return [...estado.categorias].sort((a, b) => a.codigo - b.codigo);
    }

    if (rota === "/categorias" && metodo === "POST") {
        const codigo = Number(corpo.codigo);
        const nome = String(corpo.nome || "").trim();
        if (!Number.isInteger(codigo) || codigo <= 0) {
            throw new Error("Código de categoria inválido");
        }
        if (nome.length < 2) {
            throw new Error("Nome da categoria precisa de pelo menos 2 caracteres");
        }
        if (estado.categorias.some((c) => c.codigo === codigo)) {
            throw new Error("Código de categoria já cadastrado");
        }
        if (estado.categorias.some((c) => c.nome.toLowerCase() === nome.toLowerCase())) {
            throw new Error("Nome de categoria já cadastrado");
        }
        const nova = { codigo, nome };
        estado.categorias.push(nova);
        salvarEstadoDemo(estado);
        return nova;
    }

    const matchCategoria = rota.match(/^\/categorias\/(\d+)$/);
    if (matchCategoria && metodo === "DELETE") {
        const codigo = Number(matchCategoria[1]);
        const indice = estado.categorias.findIndex((c) => c.codigo === codigo);
        if (indice === -1) {
            throw new Error("Categoria não encontrada");
        }
        if (estado.produtos.some((p) => p.categoria_codigo === codigo)) {
            throw new Error("Não é possível excluir uma categoria que possui produtos vinculados");
        }
        estado.categorias.splice(indice, 1);
        salvarEstadoDemo(estado);
        return null;
    }

    if (rota === "/produtos" && metodo === "GET") {
        let lista = estado.produtos
            .map((p) => formatarProdutoDemo(p, estado.categorias))
            .sort((a, b) => a.codigo - b.codigo);

        const busca = (url.searchParams.get("busca") || "").trim().toLowerCase();
        const catFiltro = url.searchParams.get("categoria_codigo");
        const apenasBaixo = url.searchParams.get("apenas_estoque_baixo") === "true";

        if (catFiltro) {
            lista = lista.filter((p) => p.categoria_codigo === Number(catFiltro));
        }
        if (busca) {
            lista = lista.filter(
                (p) => p.nome.toLowerCase().includes(busca) || String(p.codigo) === busca
            );
        }
        if (apenasBaixo) {
            lista = lista.filter((p) => p.estoque_baixo);
        }
        return lista;
    }

    if (rota === "/produtos" && metodo === "POST") {
        const codigo = Number(corpo.codigo);
        const nome = String(corpo.nome || "").trim();
        const preco = Number(corpo.preco);
        const quantidade = Number(corpo.quantidade);
        const categoriaCodigo = Number(corpo.categoria_codigo);

        if (!Number.isInteger(codigo) || codigo <= 0) {
            throw new Error("O código do produto deve ser um inteiro positivo");
        }
        if (nome.length < 2) {
            throw new Error("Nome precisa de pelo menos 2 caracteres");
        }
        if (!(preco > 0)) {
            throw new Error("O preço deve ser maior que zero");
        }
        if (!Number.isInteger(quantidade) || quantidade < 0) {
            throw new Error("Quantidade inválida");
        }
        if (!estado.categorias.some((c) => c.codigo === categoriaCodigo)) {
            throw new Error("Categoria inválida");
        }
        if (estado.produtos.some((p) => p.codigo === codigo)) {
            throw new Error("Código já cadastrado");
        }
        if (estado.produtos.some((p) => p.nome.toLowerCase() === nome.toLowerCase())) {
            throw new Error("Nome já cadastrado");
        }

        const novo = { codigo, nome, preco, quantidade, categoria_codigo: categoriaCodigo };
        estado.produtos.push(novo);
        salvarEstadoDemo(estado);
        return formatarProdutoDemo(novo, estado.categorias);
    }

    const matchMov = rota.match(/^\/produtos\/(\d+)\/movimentacao$/);
    if (matchMov && metodo === "POST") {
        const codigo = Number(matchMov[1]);
        const produto = estado.produtos.find((p) => p.codigo === codigo);
        if (!produto) {
            throw new Error("Produto não encontrado");
        }
        const qtd = Number(corpo.quantidade);
        if (!Number.isInteger(qtd) || qtd <= 0) {
            throw new Error("Quantidade deve ser maior que zero");
        }
        if (corpo.tipo === "entrada") {
            produto.quantidade += qtd;
        } else if (corpo.tipo === "saida") {
            if (qtd > produto.quantidade) {
                throw new Error("Estoque insuficiente");
            }
            produto.quantidade -= qtd;
        } else {
            throw new Error("Tipo de movimentação inválido");
        }
        salvarEstadoDemo(estado);
        return formatarProdutoDemo(produto, estado.categorias);
    }

    const matchProduto = rota.match(/^\/produtos\/(\d+)$/);
    if (matchProduto && metodo === "PUT") {
        const codigo = Number(matchProduto[1]);
        const produto = estado.produtos.find((p) => p.codigo === codigo);
        if (!produto) {
            throw new Error("Produto não encontrado");
        }
        const nome = String(corpo.nome || "").trim();
        const preco = Number(corpo.preco);
        const quantidade = Number(corpo.quantidade);
        const categoriaCodigo = Number(corpo.categoria_codigo);

        if (nome.length < 2) {
            throw new Error("Nome precisa de pelo menos 2 caracteres");
        }
        if (!(preco > 0)) {
            throw new Error("O preço deve ser maior que zero");
        }
        if (!Number.isInteger(quantidade) || quantidade < 0) {
            throw new Error("Quantidade inválida");
        }
        if (!estado.categorias.some((c) => c.codigo === categoriaCodigo)) {
            throw new Error("Categoria inválida");
        }
        if (
            estado.produtos.some(
                (p) => p.codigo !== codigo && p.nome.toLowerCase() === nome.toLowerCase()
            )
        ) {
            throw new Error("Nome já cadastrado");
        }

        produto.nome = nome;
        produto.preco = preco;
        produto.quantidade = quantidade;
        produto.categoria_codigo = categoriaCodigo;
        salvarEstadoDemo(estado);
        return formatarProdutoDemo(produto, estado.categorias);
    }

    if (matchProduto && metodo === "DELETE") {
        const codigo = Number(matchProduto[1]);
        const indice = estado.produtos.findIndex((p) => p.codigo === codigo);
        if (indice === -1) {
            throw new Error("Produto não encontrado");
        }
        estado.produtos.splice(indice, 1);
        salvarEstadoDemo(estado);
        return null;
    }

    throw new Error("Rota não suportada no modo demonstração");
}


function avisar(texto, tipo = "info") {
    mensagem.textContent = texto;
    mensagem.className = `mensagem ${tipo}`;
}


async function solicitar(caminho, opcoes = {}) {
    if (modoDemoLocal) {
        return solicitarDemoLocal(caminho, opcoes);
    }

    const resposta = await fetch(caminho, opcoes);

    if (resposta.status === 204) {
        return null;
    }

    const tipoConteudo = resposta.headers.get("content-type") || "";
    let dados = null;

    if (tipoConteudo.includes("application/json")) {
        try {
            dados = await resposta.json();
        } catch {
            dados = null;
        }
    } else {
        const textoBruto = await resposta.text();
        dados = textoBruto ? { detail: textoBruto } : null;
    }

    if (!resposta.ok) {
        const detalhe = dados ? dados.detail : null;
        const texto = Array.isArray(detalhe)
            ? detalhe.map((item) => item.msg).join("; ")
            : (typeof detalhe === "string" && detalhe.trim()
                ? detalhe
                : `Erro HTTP ${resposta.status}`);

        throw new Error(texto);
    }

    return dados;
}


async function verificarSaudeApi() {
    try {
        const saude = await solicitar("/saude");
        if (saude && saude.status === "ok") {
            if (saude.modo === "demo_local") {
                statusTexto.textContent = "Modo demonstração";
                statusApi.className = "status-conexao demo";
                if (botaoRestaurarDemo) {
                    botaoRestaurarDemo.classList.remove("oculto");
                }
                return;
            }
            if (saude.modo === "demo") {
                modoDemoServidor = true;
                statusTexto.textContent = "Modo demonstração (API)";
                statusApi.className = "status-conexao demo";
                if (botaoRestaurarDemo) {
                    botaoRestaurarDemo.classList.remove("oculto");
                }
                return;
            }
            statusTexto.textContent = "Conectado ao MySQL";
            statusApi.className = "status-conexao online";
            return;
        }
        statusTexto.textContent = "Banco indisponível";
        statusApi.className = "status-conexao offline";
    } catch {
        statusTexto.textContent = "Banco indisponível";
        statusApi.className = "status-conexao offline";
    }
}


async function carregarResumo() {
    const resumo = await solicitar("/resumo");
    resumoProdutos.textContent = String(resumo.total_produtos);
    resumoUnidades.textContent = String(resumo.total_unidades);
    resumoValor.textContent = formatadorMoeda.format(Number(resumo.valor_total));
    resumoBaixo.textContent = String(resumo.produtos_estoque_baixo);
    resumoBaixo.classList.toggle("com-alerta", resumo.produtos_estoque_baixo > 0);
}


async function carregarCategorias() {
    const categorias = await solicitar("/categorias");
    categoriasAtuais = categorias;

    const categoriaSelecionadaForm = campoCategoria.value;
    const categoriaSelecionadaFiltro = filtroCategoria.value;

    campoCategoria.replaceChildren();
    filtroCategoria.replaceChildren();

    const opcaoTodas = document.createElement("option");
    opcaoTodas.value = "";
    opcaoTodas.textContent = "Todas as categorias";
    filtroCategoria.appendChild(opcaoTodas);

    for (const categoria of categorias) {
        const opcaoForm = document.createElement("option");
        opcaoForm.value = String(categoria.codigo);
        opcaoForm.textContent = `${categoria.codigo} - ${categoria.nome}`;
        campoCategoria.appendChild(opcaoForm);

        const opcaoFiltro = document.createElement("option");
        opcaoFiltro.value = String(categoria.codigo);
        opcaoFiltro.textContent = categoria.nome;
        filtroCategoria.appendChild(opcaoFiltro);
    }

    if (categoriaSelecionadaForm) {
        campoCategoria.value = categoriaSelecionadaForm;
    }
    if (categoriaSelecionadaFiltro) {
        filtroCategoria.value = categoriaSelecionadaFiltro;
    }

    renderizarListaCategorias();
}


function renderizarListaCategorias() {
    listaCategorias.replaceChildren();

    if (categoriasAtuais.length === 0) {
        const vazio = document.createElement("li");
        vazio.className = "texto-apoio";
        vazio.textContent = "Nenhuma categoria cadastrada.";
        listaCategorias.appendChild(vazio);
        return;
    }

    for (const categoria of categoriasAtuais) {
        const li = document.createElement("li");
        li.className = "item-categoria";

        const texto = document.createElement("span");
        texto.textContent = `${categoria.codigo} - ${categoria.nome}`;
        li.appendChild(texto);

        const botaoExcluir = document.createElement("button");
        botaoExcluir.type = "button";
        botaoExcluir.className = "btn-remover-cat";
        botaoExcluir.textContent = "Remover";
        botaoExcluir.addEventListener("click", () => {
            abrirModalExclusao(
                `Deseja excluir a categoria "${categoria.nome}" (código ${categoria.codigo})?`,
                () => excluirCategoria(categoria.codigo)
            );
        });
        li.appendChild(botaoExcluir);

        listaCategorias.appendChild(li);
    }
}


function criarCelula(linha, texto, classe = "") {
    const td = document.createElement("td");
    if (classe) {
        td.className = classe;
    }
    td.textContent = String(texto);
    linha.appendChild(td);
    return td;
}


function montarUrlProdutos() {
    const params = new URLSearchParams();
    const busca = filtroBusca.value.trim();
    const categoria = filtroCategoria.value;

    if (busca) {
        params.set("busca", busca);
    }
    if (categoria) {
        params.set("categoria_codigo", categoria);
    }
    if (filtroEstoqueBaixo.checked) {
        params.set("apenas_estoque_baixo", "true");
    }

    const query = params.toString();
    return query ? `/produtos?${query}` : "/produtos";
}


async function carregarProdutos(manterAviso = false) {
    try {
        const produtos = await solicitar(montarUrlProdutos());
        produtosAtuais = produtos;
        renderizarTabela(produtos);

        if (!manterAviso) {
            const texto = produtos.length === 1
                ? "1 produto encontrado."
                : `${produtos.length} produtos encontrados.`;
            avisar(texto, "info");
        }
    } catch (erro) {
        avisar(`Falha na listagem: ${erro.message}`, "erro");
    }
}


function renderizarTabela(produtos) {
    corpoTabela.replaceChildren();

    if (produtos.length === 0) {
        const tr = document.createElement("tr");
        const td = document.createElement("td");
        td.colSpan = 7;
        td.className = "celula-vazia";
        td.textContent = "Nenhum produto encontrado com os filtros atuais.";
        tr.appendChild(td);
        corpoTabela.appendChild(tr);
        return;
    }

    for (const p of produtos) {
        const tr = document.createElement("tr");
        if (codigoEmEdicao === p.codigo) {
            tr.className = "em-edicao";
        }

        criarCelula(tr, p.codigo, "col-codigo");
        criarCelula(tr, p.nome, "nome-produto");

        const tdCategoria = document.createElement("td");
        const tag = document.createElement("span");
        tag.className = "tag-categoria";
        tag.textContent = p.categoria;
        tdCategoria.appendChild(tag);
        tr.appendChild(tdCategoria);

        criarCelula(tr, formatadorMoeda.format(Number(p.preco)), "col-numero");

        const tdEstoque = document.createElement("td");
        tdEstoque.className = "col-estoque";

        const controle = document.createElement("div");
        controle.className = "controle-estoque";

        const botaoSaida = document.createElement("button");
        botaoSaida.type = "button";
        botaoSaida.className = "btn-passo";
        botaoSaida.textContent = "-";
        botaoSaida.title = "Registrar saída de estoque";
        botaoSaida.setAttribute("aria-label", `Registrar saída de ${p.nome}`);
        botaoSaida.disabled = p.quantidade === 0;
        botaoSaida.addEventListener("click", () => {
            abrirModalMovimentacao(p, "saida");
        });

        const valorQtd = document.createElement("span");
        valorQtd.className = "qtd-valor";
        valorQtd.textContent = String(p.quantidade);

        const botaoEntrada = document.createElement("button");
        botaoEntrada.type = "button";
        botaoEntrada.className = "btn-passo";
        botaoEntrada.textContent = "+";
        botaoEntrada.title = "Registrar entrada de estoque";
        botaoEntrada.setAttribute("aria-label", `Registrar entrada de ${p.nome}`);
        botaoEntrada.addEventListener("click", () => {
            abrirModalMovimentacao(p, "entrada");
        });

        controle.appendChild(botaoSaida);
        controle.appendChild(valorQtd);
        controle.appendChild(botaoEntrada);
        tdEstoque.appendChild(controle);

        if (p.quantidade === 0) {
            const alerta = document.createElement("span");
            alerta.className = "qtd-alerta zerado";
            alerta.textContent = "Sem estoque";
            tdEstoque.appendChild(alerta);
        } else if (p.estoque_baixo) {
            const alerta = document.createElement("span");
            alerta.className = "qtd-alerta baixo";
            alerta.textContent = "Estoque baixo";
            tdEstoque.appendChild(alerta);
        }

        tr.appendChild(tdEstoque);

        criarCelula(tr, formatadorMoeda.format(Number(p.valor_total)), "col-numero");

        const tdAcoes = document.createElement("td");
        tdAcoes.className = "col-acoes";

        const grupoAcoes = document.createElement("div");
        grupoAcoes.className = "grupo-acoes";

        const botaoEditar = document.createElement("button");
        botaoEditar.type = "button";
        botaoEditar.className = "btn-acao";
        botaoEditar.textContent = "Editar";
        botaoEditar.addEventListener("click", () => {
            iniciarEdicao(p.codigo);
        });
        grupoAcoes.appendChild(botaoEditar);

        const botaoExcluir = document.createElement("button");
        botaoExcluir.type = "button";
        botaoExcluir.className = "btn-acao btn-acao-excluir";
        botaoExcluir.textContent = "Excluir";
        botaoExcluir.addEventListener("click", () => {
            abrirModalExclusao(
                `Deseja excluir o produto "${p.nome}" (código ${p.codigo})?`,
                () => excluirProduto(p.codigo)
            );
        });
        grupoAcoes.appendChild(botaoExcluir);

        tdAcoes.appendChild(grupoAcoes);
        tr.appendChild(tdAcoes);
        corpoTabela.appendChild(tr);
    }
}


function cancelarEdicao() {
    codigoEmEdicao = null;
    formProduto.reset();
    campoCodigo.readOnly = false;
    tituloForm.textContent = "Cadastrar produto";
    subtituloForm.textContent = "Preencha os dados abaixo para incluir um item no estoque.";
    botaoSalvar.textContent = "Cadastrar";
    botaoCancelar.classList.add("oculto");
    renderizarTabela(produtosAtuais);
}


function iniciarEdicao(codigo) {
    const p = produtosAtuais.find((item) => item.codigo === codigo);
    if (!p) {
        return;
    }

    codigoEmEdicao = p.codigo;
    campoCodigo.value = p.codigo;
    campoCodigo.readOnly = true;
    campoNome.value = p.nome;
    campoPreco.value = p.preco;
    campoQuantidade.value = p.quantidade;
    campoCategoria.value = String(p.categoria_codigo);

    tituloForm.textContent = `Editando produto ${p.codigo}`;
    subtituloForm.textContent = "Altere os campos desejados e clique em salvar alterações.";
    botaoSalvar.textContent = "Salvar alterações";
    botaoCancelar.classList.remove("oculto");

    renderizarTabela(produtosAtuais);
    formProduto.scrollIntoView({ behavior: "smooth", block: "center" });
}


function abrirModalMovimentacao(produto, tipo) {
    movimentacaoPendente = { codigo: produto.codigo, nome: produto.nome, tipo };
    const ehEntrada = tipo === "entrada";

    tituloMovimentacao.textContent = ehEntrada
        ? "Entrada de estoque"
        : "Saída de estoque";
    descricaoMovimentacao.textContent =
        `${produto.nome} (código ${produto.codigo}). Saldo atual: ${produto.quantidade} unidade(s).`;

    campoQtdMovimentacao.value = "1";
    campoQtdMovimentacao.max = ehEntrada ? "" : String(produto.quantidade);
    confirmarMovimentacao.textContent = ehEntrada ? "Confirmar entrada" : "Confirmar saída";
    confirmarMovimentacao.className = ehEntrada
        ? "btn-confirmar-entrada"
        : "btn-confirmar-saida";

    modalMovimentacao.showModal();
    campoQtdMovimentacao.focus();
}


function abrirModalExclusao(texto, callback) {
    descricaoExclusao.textContent = texto;
    acaoExclusaoPendente = callback;
    modalExclusao.showModal();
}


async function atualizarTelaCompleta(mensagemSucesso = null) {
    await Promise.all([
        carregarResumo(),
        carregarProdutos(Boolean(mensagemSucesso)),
    ]);
    if (mensagemSucesso) {
        avisar(mensagemSucesso, "sucesso");
    }
}


formProduto.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const editando = codigoEmEdicao !== null;
    const dados = {
        nome: campoNome.value.trim(),
        preco: Number(campoPreco.value),
        quantidade: Number(campoQuantidade.value),
        categoria_codigo: Number(campoCategoria.value),
    };

    const textoOriginal = botaoSalvar.textContent;
    botaoSalvar.disabled = true;
    botaoSalvar.textContent = "Salvando...";

    try {
        if (!editando) {
            dados.codigo = Number(campoCodigo.value);
            await solicitar("/produtos", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(dados),
            });
        } else {
            await solicitar(`/produtos/${codigoEmEdicao}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(dados),
            });
        }

        cancelarEdicao();
        await atualizarTelaCompleta(
            editando
                ? "Produto atualizado com sucesso."
                : "Produto cadastrado com sucesso."
        );
    } catch (erro) {
        avisar(`Não foi possível salvar: ${erro.message}`, "erro");
    } finally {
        botaoSalvar.disabled = false;
        botaoSalvar.textContent = codigoEmEdicao === null ? "Cadastrar" : textoOriginal;
    }
});


formCategoria.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const dados = {
        codigo: Number(campoCatCodigo.value),
        nome: campoCatNome.value.trim(),
    };

    botaoSalvarCategoria.disabled = true;
    botaoSalvarCategoria.textContent = "Salvando...";

    try {
        await solicitar("/categorias", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dados),
        });

        formCategoria.reset();
        await carregarCategorias();
        avisar(`Categoria "${dados.nome}" cadastrada com sucesso.`, "sucesso");
    } catch (erro) {
        avisar(`Não foi possível cadastrar a categoria: ${erro.message}`, "erro");
    } finally {
        botaoSalvarCategoria.disabled = false;
        botaoSalvarCategoria.textContent = "Adicionar";
    }
});


formMovimentacao.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    if (!movimentacaoPendente) {
        return;
    }

    const quantidade = Number(campoQtdMovimentacao.value);
    const { codigo, nome, tipo } = movimentacaoPendente;

    confirmarMovimentacao.disabled = true;
    try {
        const atualizado = await solicitar(`/produtos/${codigo}/movimentacao`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ tipo, quantidade }),
        });

        modalMovimentacao.close();
        movimentacaoPendente = null;

        if (codigoEmEdicao === codigo) {
            campoQuantidade.value = atualizado.quantidade;
        }

        const textoTipo = tipo === "entrada" ? "Entrada" : "Saída";
        await atualizarTelaCompleta(
            `${textoTipo} de ${quantidade} un. em "${nome}". Novo saldo: ${atualizado.quantidade} un.`
        );
    } catch (erro) {
        modalMovimentacao.close();
        avisar(`Não foi possível movimentar o estoque: ${erro.message}`, "erro");
    } finally {
        confirmarMovimentacao.disabled = false;
    }
});


cancelarMovimentacao.addEventListener("click", () => {
    movimentacaoPendente = null;
    modalMovimentacao.close();
});


cancelarExclusao.addEventListener("click", () => {
    acaoExclusaoPendente = null;
    modalExclusao.close();
});


confirmarExclusao.addEventListener("click", async () => {
    if (!acaoExclusaoPendente) {
        modalExclusao.close();
        return;
    }

    const executarAcao = acaoExclusaoPendente;
    acaoExclusaoPendente = null;
    confirmarExclusao.disabled = true;

    try {
        await executarAcao();
    } finally {
        confirmarExclusao.disabled = false;
        modalExclusao.close();
    }
});


async function excluirProduto(codigo) {
    try {
        await solicitar(`/produtos/${codigo}`, { method: "DELETE" });

        if (codigoEmEdicao === codigo) {
            cancelarEdicao();
        }

        await atualizarTelaCompleta(`Produto ${codigo} excluído com sucesso.`);
    } catch (erro) {
        avisar(`Não foi possível excluir: ${erro.message}`, "erro");
    }
}


async function excluirCategoria(codigo) {
    try {
        await solicitar(`/categorias/${codigo}`, { method: "DELETE" });
        await carregarCategorias();
        avisar(`Categoria ${codigo} excluída com sucesso.`, "sucesso");
    } catch (erro) {
        avisar(`Não foi possível excluir a categoria: ${erro.message}`, "erro");
    }
}


if (botaoRestaurarDemo) {
    botaoRestaurarDemo.addEventListener("click", async () => {
        if (!modoDemoLocal && !modoDemoServidor) {
            return;
        }
        try {
            await solicitar("/demo/resetar", { method: "POST" });
            cancelarEdicao();
            filtroBusca.value = "";
            filtroCategoria.value = "";
            filtroEstoqueBaixo.checked = false;
            await carregarCategorias();
            await atualizarTelaCompleta("Dados de demonstração restaurados.");
        } catch (erro) {
            avisar(`Não foi possível restaurar a demonstração: ${erro.message}`, "erro");
        }
    });
}

// Filtros e eventos dos botões
botaoCancelar.addEventListener("click", cancelarEdicao);

botaoAtualizar.addEventListener("click", async () => {
    await verificarSaudeApi();
    await carregarCategorias();
    await atualizarTelaCompleta();
});

filtroBusca.addEventListener("input", () => {
    clearTimeout(timerBusca);
    timerBusca = setTimeout(() => {
        carregarProdutos();
    }, 220);
});

filtroCategoria.addEventListener("change", () => carregarProdutos());
filtroEstoqueBaixo.addEventListener("change", () => carregarProdutos());

botaoLimparFiltros.addEventListener("click", () => {
    filtroBusca.value = "";
    filtroCategoria.value = "";
    filtroEstoqueBaixo.checked = false;
    carregarProdutos();
});


async function iniciar() {
    try {
        await verificarSaudeApi();
        await carregarCategorias();
        await atualizarTelaCompleta();
    } catch (erro) {
        avisar(`Erro ao iniciar o sistema: ${erro.message}`, "erro");
    }
}

iniciar();
