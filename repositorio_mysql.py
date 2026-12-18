"""Repositório MySQL da Loja Ponto Certo.

Centraliza as consultas de produtos e categorias usando pool de conexões
e queries parametrizadas.
"""

import mysql.connector

from banco import conectar, testar_conexao
from categoria import Categoria
from produto import Produto

SQL_LISTA = """
SELECT p.codigo, p.nome, p.preco, p.quantidade,
       p.categoria_codigo, c.nome AS categoria_nome
FROM produtos AS p
JOIN categorias AS c
  ON c.codigo = p.categoria_codigo
"""


class RepositorioMySQL:
    @staticmethod
    def _produto_da_linha(linha):
        categoria = Categoria(
            int(linha["categoria_codigo"]),
            linha["categoria_nome"],
        )
        return Produto(
            linha["nome"],
            linha["preco"],
            int(linha["quantidade"]),
            int(linha["codigo"]),
            categoria,
        )

    @staticmethod
    def _categoria_da_linha(linha):
        return Categoria(
            int(linha["codigo"]),
            linha["nome"],
        )

    def verificar_conexao(self):
        return testar_conexao()

    def listar(
        self,
        busca=None,
        categoria_codigo=None,
        apenas_estoque_baixo=False,
        limite_estoque_baixo=5,
    ):
        condicoes = []
        parametros = []

        if categoria_codigo is not None:
            condicoes.append("p.categoria_codigo = %s")
            parametros.append(categoria_codigo)

        if busca and busca.strip():
            termo = busca.strip()
            if termo.isdigit():
                condicoes.append("(LOWER(p.nome) LIKE LOWER(%s) OR p.codigo = %s)")
                parametros.extend([f"%{termo}%", int(termo)])
            else:
                condicoes.append("LOWER(p.nome) LIKE LOWER(%s)")
                parametros.append(f"%{termo}%")

        if apenas_estoque_baixo:
            condicoes.append("p.quantidade <= %s")
            parametros.append(limite_estoque_baixo)

        sql = SQL_LISTA
        if condicoes:
            sql += " WHERE " + " AND ".join(condicoes)
        sql += " ORDER BY p.codigo"

        conexao = conectar()
        try:
            cursor = conexao.cursor(dictionary=True)
            try:
                cursor.execute(sql, tuple(parametros))
                linhas = cursor.fetchall()
                return [self._produto_da_linha(linha) for linha in linhas]
            finally:
                cursor.close()
        finally:
            conexao.close()

    def buscar(self, codigo):
        conexao = conectar()
        try:
            cursor = conexao.cursor(dictionary=True)
            try:
                cursor.execute(SQL_LISTA + " WHERE p.codigo = %s", (codigo,))
                linha = cursor.fetchone()
            finally:
                cursor.close()
        finally:
            conexao.close()

        if linha is None:
            raise ValueError("Produto não encontrado")
        return self._produto_da_linha(linha)

    def cadastrar(self, produto):
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            try:
                cursor.execute(
                    """INSERT INTO produtos
                       (codigo, nome, preco, quantidade, categoria_codigo)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (
                        produto.codigo,
                        produto.nome,
                        produto.preco,
                        produto.quantidade,
                        produto.categoria.codigo,
                    ),
                )
                conexao.commit()
            except mysql.connector.IntegrityError as erro:
                conexao.rollback()
                if erro.errno == 1062:
                    raise ValueError("Código ou nome já cadastrado") from erro
                if erro.errno == 1452:
                    raise ValueError("Categoria inválida") from erro
                raise
            except Exception:
                conexao.rollback()
                raise
            finally:
                cursor.close()
        finally:
            conexao.close()

        return produto

    def atualizar(self, produto):
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            try:
                cursor.execute(
                    "SELECT 1 FROM produtos WHERE codigo = %s",
                    (produto.codigo,),
                )
                if cursor.fetchone() is None:
                    raise ValueError("Produto não encontrado")

                cursor.execute(
                    """UPDATE produtos
                       SET nome = %s, preco = %s, quantidade = %s,
                           categoria_codigo = %s
                       WHERE codigo = %s""",
                    (
                        produto.nome,
                        produto.preco,
                        produto.quantidade,
                        produto.categoria.codigo,
                        produto.codigo,
                    ),
                )
                conexao.commit()
            except mysql.connector.IntegrityError as erro:
                conexao.rollback()
                if erro.errno == 1062:
                    raise ValueError("Nome já cadastrado") from erro
                if erro.errno == 1452:
                    raise ValueError("Categoria inválida") from erro
                raise
            except Exception:
                conexao.rollback()
                raise
            finally:
                cursor.close()
        finally:
            conexao.close()

        return produto

    def remover(self, codigo):
        conexao = conectar()
        try:
            cursor = conexao.cursor(dictionary=True)
            try:
                cursor.execute(SQL_LISTA + " WHERE p.codigo = %s", (codigo,))
                linha = cursor.fetchone()
                if linha is None:
                    raise ValueError("Produto não encontrado")

                cursor.execute(
                    "DELETE FROM produtos WHERE codigo = %s",
                    (codigo,),
                )
                conexao.commit()
                return self._produto_da_linha(linha)
            except Exception:
                conexao.rollback()
                raise
            finally:
                cursor.close()
        finally:
            conexao.close()

    def nome_ja_existe(self, nome, ignorar_codigo=None):
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            try:
                cursor.execute(
                    """SELECT 1 FROM produtos
                       WHERE LOWER(TRIM(nome)) = LOWER(%s)
                       AND (%s IS NULL OR codigo <> %s)
                       LIMIT 1""",
                    (nome.strip(), ignorar_codigo, ignorar_codigo),
                )
                return cursor.fetchone() is not None
            finally:
                cursor.close()
        finally:
            conexao.close()

    def movimentar_estoque(self, codigo, tipo, quantidade):
        conexao = conectar()
        try:
            cursor = conexao.cursor(dictionary=True)
            try:
                cursor.execute(
                    SQL_LISTA + " WHERE p.codigo = %s FOR UPDATE",
                    (codigo,),
                )
                linha = cursor.fetchone()
                if linha is None:
                    raise ValueError("Produto não encontrado")

                produto = self._produto_da_linha(linha)
                if tipo == "entrada":
                    produto.adicionar_estoque(quantidade)
                elif tipo == "saida":
                    produto.retirar_estoque(quantidade)
                else:
                    raise ValueError("Tipo de movimentação inválido")

                cursor.execute(
                    "UPDATE produtos SET quantidade = %s WHERE codigo = %s",
                    (produto.quantidade, produto.codigo),
                )
                conexao.commit()
                return produto
            except Exception:
                conexao.rollback()
                raise
            finally:
                cursor.close()
        finally:
            conexao.close()

    def listar_categorias(self):
        conexao = conectar()
        try:
            cursor = conexao.cursor(dictionary=True)
            try:
                cursor.execute(
                    "SELECT codigo, nome FROM categorias ORDER BY codigo"
                )
                linhas = cursor.fetchall()
                return [self._categoria_da_linha(linha) for linha in linhas]
            finally:
                cursor.close()
        finally:
            conexao.close()

    def buscar_categoria(self, codigo):
        conexao = conectar()
        try:
            cursor = conexao.cursor(dictionary=True)
            try:
                cursor.execute(
                    "SELECT codigo, nome FROM categorias WHERE codigo = %s",
                    (codigo,),
                )
                linha = cursor.fetchone()
            finally:
                cursor.close()
        finally:
            conexao.close()

        if linha is None:
            raise ValueError("Categoria não encontrada")
        return self._categoria_da_linha(linha)

    def cadastrar_categoria(self, categoria):
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            try:
                cursor.execute(
                    """SELECT 1 FROM categorias
                       WHERE LOWER(TRIM(nome)) = LOWER(%s)
                       LIMIT 1""",
                    (categoria.nome,),
                )
                if cursor.fetchone() is not None:
                    raise ValueError("Nome de categoria já cadastrado")

                cursor.execute(
                    "INSERT INTO categorias (codigo, nome) VALUES (%s, %s)",
                    (categoria.codigo, categoria.nome),
                )
                conexao.commit()
            except mysql.connector.IntegrityError as erro:
                conexao.rollback()
                if erro.errno == 1062:
                    raise ValueError("Código ou nome de categoria já cadastrado") from erro
                raise
            except Exception:
                conexao.rollback()
                raise
            finally:
                cursor.close()
        finally:
            conexao.close()

        return categoria

    def atualizar_categoria(self, categoria):
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            try:
                cursor.execute(
                    "SELECT 1 FROM categorias WHERE codigo = %s",
                    (categoria.codigo,),
                )
                if cursor.fetchone() is None:
                    raise ValueError("Categoria não encontrada")

                cursor.execute(
                    """SELECT 1 FROM categorias
                       WHERE LOWER(TRIM(nome)) = LOWER(%s)
                       AND codigo <> %s
                       LIMIT 1""",
                    (categoria.nome, categoria.codigo),
                )
                if cursor.fetchone() is not None:
                    raise ValueError("Nome de categoria já cadastrado")

                cursor.execute(
                    "UPDATE categorias SET nome = %s WHERE codigo = %s",
                    (categoria.nome, categoria.codigo),
                )
                conexao.commit()
            except mysql.connector.IntegrityError as erro:
                conexao.rollback()
                if erro.errno == 1062:
                    raise ValueError("Nome de categoria já cadastrado") from erro
                raise
            except Exception:
                conexao.rollback()
                raise
            finally:
                cursor.close()
        finally:
            conexao.close()

        return categoria

    def remover_categoria(self, codigo):
        conexao = conectar()
        try:
            cursor = conexao.cursor(dictionary=True)
            try:
                cursor.execute(
                    "SELECT codigo, nome FROM categorias WHERE codigo = %s",
                    (codigo,),
                )
                linha = cursor.fetchone()
                if linha is None:
                    raise ValueError("Categoria não encontrada")

                cursor.execute(
                    "DELETE FROM categorias WHERE codigo = %s",
                    (codigo,),
                )
                conexao.commit()
                return self._categoria_da_linha(linha)
            except mysql.connector.IntegrityError as erro:
                conexao.rollback()
                if erro.errno == 1451:
                    raise ValueError(
                        "Não é possível excluir uma categoria que possui produtos vinculados"
                    ) from erro
                raise
            except Exception:
                conexao.rollback()
                raise
            finally:
                cursor.close()
        finally:
            conexao.close()
