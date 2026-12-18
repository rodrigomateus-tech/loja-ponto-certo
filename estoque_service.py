from categoria import Categoria
from produto import Produto


class EstoqueService:
    """Repositório em memória usado nas primeiras aulas e nos testes automatizados."""

    def __init__(self, categorias_iniciais=None):
        self.produtos = {}
        if categorias_iniciais is None:
            categorias_iniciais = [
                Categoria(1, "Papelaria"),
                Categoria(2, "Informática"),
            ]
        self.categorias = {c.codigo: c for c in categorias_iniciais}

    def listar(
        self,
        busca=None,
        categoria_codigo=None,
        apenas_estoque_baixo=False,
        limite_estoque_baixo=5,
    ):
        resultado = sorted(self.produtos.values(), key=lambda p: p.codigo)

        if categoria_codigo is not None:
            resultado = [
                p for p in resultado
                if p.categoria.codigo == categoria_codigo
            ]

        if busca:
            termo = busca.strip().casefold()
            resultado = [
                p for p in resultado
                if termo in p.nome.casefold() or termo == str(p.codigo)
            ]

        if apenas_estoque_baixo:
            resultado = [
                p for p in resultado
                if p.estoque_baixo(limite_estoque_baixo)
            ]

        return resultado

    def buscar(self, codigo):
        if codigo not in self.produtos:
            raise ValueError("Produto não encontrado")
        return self.produtos[codigo]

    def cadastrar(self, produto):
        if produto.codigo in self.produtos:
            raise ValueError("Código já cadastrado")
        if self.nome_ja_existe(produto.nome):
            raise ValueError("Nome já cadastrado")
        if produto.categoria.codigo not in self.categorias:
            raise ValueError("Categoria inválida")
        self.produtos[produto.codigo] = produto
        return produto

    def remover(self, codigo):
        if codigo not in self.produtos:
            raise ValueError("Produto não encontrado")
        return self.produtos.pop(codigo)

    def atualizar_preco(self, codigo, novo_preco):
        produto = self.buscar(codigo)
        produto.preco = novo_preco
        return produto

    def atualizar(self, produto):
        if produto.codigo not in self.produtos:
            raise ValueError("Produto não encontrado")
        if self.nome_ja_existe(produto.nome, ignorar_codigo=produto.codigo):
            raise ValueError("Nome já cadastrado")
        if produto.categoria.codigo not in self.categorias:
            raise ValueError("Categoria inválida")
        self.produtos[produto.codigo] = produto
        return produto

    def nome_ja_existe(self, nome, ignorar_codigo=None):
        normalizado = nome.strip().casefold()
        return any(
            p.nome.strip().casefold() == normalizado
            and p.codigo != ignorar_codigo
            for p in self.produtos.values()
        )

    def movimentar_estoque(self, codigo, tipo, quantidade):
        produto = self.buscar(codigo)
        if tipo == "entrada":
            produto.adicionar_estoque(quantidade)
        elif tipo == "saida":
            produto.retirar_estoque(quantidade)
        else:
            raise ValueError("Tipo de movimentação inválido")
        return produto

    def listar_categorias(self):
        return sorted(self.categorias.values(), key=lambda c: c.codigo)

    def buscar_categoria(self, codigo):
        if codigo not in self.categorias:
            raise ValueError("Categoria não encontrada")
        return self.categorias[codigo]

    def categoria_nome_existe(self, nome, ignorar_codigo=None):
        normalizado = nome.strip().casefold()
        return any(
            c.nome.strip().casefold() == normalizado
            and c.codigo != ignorar_codigo
            for c in self.categorias.values()
        )

    def cadastrar_categoria(self, categoria):
        if categoria.codigo in self.categorias:
            raise ValueError("Código de categoria já cadastrado")
        if self.categoria_nome_existe(categoria.nome):
            raise ValueError("Nome de categoria já cadastrado")
        self.categorias[categoria.codigo] = categoria
        return categoria

    def atualizar_categoria(self, categoria):
        if categoria.codigo not in self.categorias:
            raise ValueError("Categoria não encontrada")
        if self.categoria_nome_existe(categoria.nome, ignorar_codigo=categoria.codigo):
            raise ValueError("Nome de categoria já cadastrado")
        self.categorias[categoria.codigo] = categoria
        for produto in self.produtos.values():
            if produto.categoria.codigo == categoria.codigo:
                produto.categoria = categoria
        return categoria

    def remover_categoria(self, codigo):
        if codigo not in self.categorias:
            raise ValueError("Categoria não encontrada")
        em_uso = any(
            p.categoria.codigo == codigo for p in self.produtos.values()
        )
        if em_uso:
            raise ValueError(
                "Não é possível excluir uma categoria que possui produtos vinculados"
            )
        return self.categorias.pop(codigo)

    def verificar_conexao(self):
        return True


def criar_estoque_demo():
    """Cria um repositório em memória já preenchido para demonstração."""
    categorias = [
        Categoria(1, "Papelaria"),
        Categoria(2, "Informática"),
        Categoria(3, "Escritório"),
    ]
    servico = EstoqueService(categorias_iniciais=categorias)
    papelaria, informatica, escritorio = categorias

    produtos_exemplo = [
        Produto("Caderno Universitário 200 Folhas", "24.90", 18, 101, papelaria),
        Produto("Caneta Esferográfica Azul (Cx. 12)", "16.50", 4, 102, papelaria),
        Produto("Resma Papel Sulfite A4 500 Folhas", "29.90", 12, 103, papelaria),
        Produto("Mouse Óptico USB", "42.00", 9, 201, informatica),
        Produto("Teclado Padrão ABNT2", "79.90", 3, 202, informatica),
        Produto("Pendrive 64GB USB 3.0", "49.90", 0, 203, informatica),
        Produto("Grampeador Metálico 26/6", "34.50", 7, 301, escritorio),
        Produto("Organizador de Mesa Acrílico", "38.00", 2, 302, escritorio),
    ]
    for produto in produtos_exemplo:
        servico.cadastrar(produto)

    return servico

