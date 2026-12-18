"""Teste manual rápido de conexão e leitura no MySQL.

Executar da raiz do projeto: python teste_repositorio.py
Para a suíte automatizada completa, rode: python -m unittest discover -s tests -v
"""

import mysql.connector

from repositorio_mysql import RepositorioMySQL


def main():
    estoque = RepositorioMySQL()
    try:
        estoque.verificar_conexao()
        print("Conexão com MySQL: OK")

        categorias = estoque.listar_categorias()
        print("Categorias encontradas:", len(categorias))
        for categoria in categorias:
            print(" ", categoria.exibir())

        produtos = estoque.listar()
        print("Produtos encontrados:", len(produtos))
        for produto in produtos:
            print(
                f"  {produto.codigo} | {produto.nome} | "
                f"{produto.categoria.nome} | R$ {produto.preco:.2f} | "
                f"{produto.quantidade} un."
            )
    except (mysql.connector.Error, RuntimeError) as erro:
        print("Não foi possível testar o MySQL:", erro)


if __name__ == "__main__":
    main()
