"""Contrato comum para o repositório em memória e o repositório MySQL."""

from typing import Optional, Protocol

from categoria import Categoria
from produto import Produto


class RepositorioEstoque(Protocol):
    def listar(
        self,
        busca: Optional[str] = None,
        categoria_codigo: Optional[int] = None,
        apenas_estoque_baixo: bool = False,
        limite_estoque_baixo: int = 5,
    ) -> list[Produto]:
        ...

    def buscar(self, codigo: int) -> Produto:
        ...

    def cadastrar(self, produto: Produto) -> Produto:
        ...

    def atualizar(self, produto: Produto) -> Produto:
        ...

    def remover(self, codigo: int) -> Produto:
        ...

    def nome_ja_existe(
        self,
        nome: str,
        ignorar_codigo: Optional[int] = None,
    ) -> bool:
        ...

    def movimentar_estoque(
        self,
        codigo: int,
        tipo: str,
        quantidade: int,
    ) -> Produto:
        ...

    def listar_categorias(self) -> list[Categoria]:
        ...

    def buscar_categoria(self, codigo: int) -> Categoria:
        ...

    def cadastrar_categoria(self, categoria: Categoria) -> Categoria:
        ...

    def atualizar_categoria(self, categoria: Categoria) -> Categoria:
        ...

    def remover_categoria(self, codigo: int) -> Categoria:
        ...

    def verificar_conexao(self) -> bool:
        ...
