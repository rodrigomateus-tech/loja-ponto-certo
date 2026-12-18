from decimal import Decimal
import unittest

from categoria import Categoria
from estoque_service import EstoqueService
from produto import Produto


class TestEstoqueService(unittest.TestCase):
    def setUp(self):
        self.estoque = EstoqueService()
        self.papelaria = self.estoque.buscar_categoria(1)
        self.informatica = self.estoque.buscar_categoria(2)

    def test_crud_produtos_e_filtros(self):
        caderno = Produto("Caderno Espiral", 18.50, 12, 101, self.papelaria)
        mouse = Produto("Mouse Sem Fio", 79.90, 2, 102, self.informatica)

        self.estoque.cadastrar(caderno)
        self.estoque.cadastrar(mouse)

        self.assertEqual(len(self.estoque.listar()), 2)
        self.assertEqual(len(self.estoque.listar(busca="mouse")), 1)
        self.assertEqual(len(self.estoque.listar(busca="101")), 1)
        self.assertEqual(len(self.estoque.listar(categoria_codigo=1)), 1)
        self.assertEqual(len(self.estoque.listar(apenas_estoque_baixo=True)), 1)

        with self.assertRaises(ValueError):
            self.estoque.cadastrar(
                Produto("caderno espiral", 20.0, 5, 103, self.papelaria)
            )

        atualizado = Produto("Caderno Universitário", 22.00, 15, 101, self.papelaria)
        self.estoque.atualizar(atualizado)
        buscado = self.estoque.buscar(101)
        self.assertEqual(buscado.nome, "Caderno Universitário")
        self.assertEqual(buscado.preco, Decimal("22.00"))

        removido = self.estoque.remover(102)
        self.assertEqual(removido.codigo, 102)
        self.assertEqual(len(self.estoque.listar()), 1)

    def test_movimentar_estoque(self):
        produto = Produto("Teclado Mecânico", 250.00, 4, 201, self.informatica)
        self.estoque.cadastrar(produto)

        self.estoque.movimentar_estoque(201, "entrada", 6)
        self.assertEqual(self.estoque.buscar(201).quantidade, 10)

        self.estoque.movimentar_estoque(201, "saida", 3)
        self.assertEqual(self.estoque.buscar(201).quantidade, 7)

        with self.assertRaises(ValueError):
            self.estoque.movimentar_estoque(201, "saida", 20)

    def test_crud_categorias_e_bloqueio_exclusao_em_uso(self):
        nova = Categoria(3, "Acessórios")
        self.estoque.cadastrar_categoria(nova)
        self.assertEqual(len(self.estoque.listar_categorias()), 3)

        self.estoque.cadastrar(Produto("Capa Notebook", 60.0, 8, 301, nova))

        with self.assertRaises(ValueError):
            self.estoque.remover_categoria(3)

        self.estoque.remover(301)
        self.estoque.remover_categoria(3)
        self.assertEqual(len(self.estoque.listar_categorias()), 2)


if __name__ == "__main__":
    unittest.main()
