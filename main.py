"""Interface de terminal (CLI) da Loja Ponto Certo.

Desenvolvido por Rodrigo Mateus, com auxílio do Professor Possidônio
da Firjan/Senai Maracanã.
Começou em memória e agora tenta conectar no MySQL primeiro, com opção de rodar
em memória caso o banco esteja desligado.
"""

from decimal import Decimal, InvalidOperation

import mysql.connector

from categoria import Categoria
from estoque_service import EstoqueService
from produto import Produto
from repositorio_mysql import RepositorioMySQL


def ler_inteiro(mensagem):
    texto = input(mensagem).strip()
    try:
        return int(texto)
    except ValueError as erro:
        raise ValueError("Digite um número inteiro válido") from erro


def ler_preco(mensagem):
    texto = input(mensagem).strip().replace(",", ".")
    try:
        return Decimal(texto)
    except InvalidOperation as erro:
        raise ValueError("Digite um preço válido") from erro


def mostrar_menu():
    print("\n=== LOJA PONTO CERTO (Firjan/Senai Maracanã) ===")
    print("1 - Cadastrar produto")
    print("2 - Listar produtos")
    print("3 - Consultar produto por código")
    print("4 - Editar produto")
    print("5 - Entrada de estoque")
    print("6 - Saída de estoque")
    print("7 - Remover produto")
    print("8 - Gerenciar categorias")
    print("9 - Resumo do estoque")
    print("0 - Sair")


def escolher_categoria(estoque):
    categorias = estoque.listar_categorias()
    if not categorias:
        raise ValueError("Nenhuma categoria cadastrada. Cadastre uma categoria primeiro.")

    print("Categorias disponíveis:")
    for categoria in categorias:
        print(f"  {categoria.exibir()}")

    codigo_categoria = ler_inteiro("Código da categoria: ")
    return estoque.buscar_categoria(codigo_categoria)


def cadastrar_produto(estoque):
    codigo = ler_inteiro("Código: ")
    nome = input("Nome: ").strip()
    if estoque.nome_ja_existe(nome):
        raise ValueError("Já existe um produto com esse nome")

    preco = ler_preco("Preço: ")
    quantidade = ler_inteiro("Quantidade inicial: ")
    categoria = escolher_categoria(estoque)

    produto = Produto(nome, preco, quantidade, codigo, categoria)
    estoque.cadastrar(produto)
    print("Produto cadastrado com sucesso!")


def listar_produtos(estoque):
    filtro = input("Filtrar por nome ou código (Enter para ver todos): ").strip()
    produtos = estoque.listar(busca=filtro or None)
    if not produtos:
        print("Nenhum produto encontrado.")
        return

    for produto in produtos:
        aviso = " [ESTOQUE BAIXO]" if produto.estoque_baixo() else ""
        print(
            f"{produto.codigo} | {produto.nome} | "
            f"{produto.categoria.nome} | "
            f"R$ {produto.preco:.2f} | {produto.quantidade} un.{aviso}"
        )


def consultar_produto(estoque):
    codigo = ler_inteiro("Código: ")
    produto = estoque.buscar(codigo)
    print("Código:", produto.codigo)
    print("Nome:", produto.nome)
    print("Categoria:", produto.categoria.nome)
    print(f"Preço: R$ {produto.preco:.2f}")
    print("Estoque:", produto.quantidade)
    print(f"Valor em estoque: R$ {produto.valor_total():.2f}")


def editar_produto(estoque):
    codigo = ler_inteiro("Código do produto para editar: ")
    atual = estoque.buscar(codigo)
    print(f"Editando: {atual.nome} (Enter mantém o valor atual)")

    novo_nome = input(f"Nome [{atual.nome}]: ").strip() or atual.nome
    if estoque.nome_ja_existe(novo_nome, ignorar_codigo=codigo):
        raise ValueError("Já existe outro produto com esse nome")

    preco_texto = input(f"Preço [{atual.preco:.2f}]: ").strip().replace(",", ".")
    novo_preco = Decimal(preco_texto) if preco_texto else atual.preco

    qtd_texto = input(f"Quantidade [{atual.quantidade}]: ").strip()
    nova_quantidade = int(qtd_texto) if qtd_texto else atual.quantidade

    trocar_cat = input(
        f"Trocar categoria (atual: {atual.categoria.exibir()})? [s/N]: "
    ).strip().lower()
    nova_categoria = (
        escolher_categoria(estoque) if trocar_cat == "s" else atual.categoria
    )

    atualizado = Produto(
        novo_nome,
        novo_preco,
        nova_quantidade,
        codigo,
        nova_categoria,
    )
    estoque.atualizar(atualizado)
    print("Produto atualizado com sucesso!")


def movimentar(estoque, entrada):
    codigo = ler_inteiro("Código: ")
    quantidade = ler_inteiro("Quantidade: ")
    tipo = "entrada" if entrada else "saida"
    produto = estoque.movimentar_estoque(codigo, tipo, quantidade)
    print(f"Novo saldo de {produto.nome}: {produto.quantidade} un.")


def remover_produto(estoque):
    codigo = ler_inteiro("Código para remover: ")
    produto = estoque.remover(codigo)
    print("Produto removido:", produto.nome)


def gerenciar_categorias(estoque):
    print("\n--- Categorias ---")
    print("1 - Listar categorias")
    print("2 - Cadastrar categoria")
    print("3 - Remover categoria")
    escolha = input("Opção: ").strip()

    if escolha == "1":
        for categoria in estoque.listar_categorias():
            print(" ", categoria.exibir())
    elif escolha == "2":
        codigo = ler_inteiro("Código da categoria: ")
        nome = input("Nome da categoria: ").strip()
        categoria = Categoria(codigo, nome)
        estoque.cadastrar_categoria(categoria)
        print("Categoria cadastrada com sucesso!")
    elif escolha == "3":
        codigo = ler_inteiro("Código da categoria para remover: ")
        removida = estoque.remover_categoria(codigo)
        print("Categoria removida:", removida.nome)
    else:
        print("Opção inválida.")


def exibir_resumo(estoque):
    produtos = estoque.listar()
    total_unidades = sum(p.quantidade for p in produtos)
    valor_total = sum((p.valor_total() for p in produtos), Decimal("0.00"))
    baixo = sum(1 for p in produtos if p.estoque_baixo())
    print(f"Produtos cadastrados: {len(produtos)}")
    print(f"Total de unidades: {total_unidades}")
    print(f"Produtos com estoque baixo: {baixo}")
    print(f"Valor total em estoque: R$ {valor_total:.2f}")


def iniciar_repositorio():
    repositorio_mysql = RepositorioMySQL()
    try:
        repositorio_mysql.verificar_conexao()
        print("Conectado ao MySQL com sucesso.")
        return repositorio_mysql
    except (mysql.connector.Error, RuntimeError) as erro:
        print("Aviso: não foi possível conectar ao MySQL:", erro)
        resposta = input("Deseja continuar em memória apenas para testes? [s/N]: ").strip().lower()
        if resposta == "s":
            print("Rodando em memória (os dados serão perdidos ao fechar).")
            return EstoqueService()
        raise SystemExit(1)


def executar():
    estoque = iniciar_repositorio()

    while True:
        mostrar_menu()
        try:
            opcao = input("Escolha: ").strip()
            if opcao == "0":
                print("Até a próxima!")
                break
            elif opcao == "1":
                cadastrar_produto(estoque)
            elif opcao == "2":
                listar_produtos(estoque)
            elif opcao == "3":
                consultar_produto(estoque)
            elif opcao == "4":
                editar_produto(estoque)
            elif opcao == "5":
                movimentar(estoque, entrada=True)
            elif opcao == "6":
                movimentar(estoque, entrada=False)
            elif opcao == "7":
                remover_produto(estoque)
            elif opcao == "8":
                gerenciar_categorias(estoque)
            elif opcao == "9":
                exibir_resumo(estoque)
            else:
                print("Opção inválida.")
        except (ValueError, InvalidOperation) as erro:
            print("Não foi possível concluir:", erro)
        except mysql.connector.Error as erro:
            print("Erro ao falar com o MySQL:", erro)
        except (EOFError, KeyboardInterrupt):
            print("\nPrograma encerrado.")
            break


if __name__ == "__main__":
    executar()
