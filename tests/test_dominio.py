from decimal import Decimal
import unittest

from categoria import Categoria
from produto import Produto


class TestDominio(unittest.TestCase):
    def test_criar_categoria_valida(self):
        cat = Categoria(1, "  Papelaria  ", "Itens de escritório")
        self.assertEqual(cat.codigo, 1)
        self.assertEqual(cat.nome, "Papelaria")
        self.assertEqual(cat.exibir(), "1 - Papelaria")

    def test_categoria_invalida(self):
        with self.assertRaises(ValueError):
            Categoria(0, "Papelaria")
        with self.assertRaises(ValueError):
            Categoria(1, "A")

    def test_criar_produto_com_decimal(self):
        cat = Categoria(1, "Papelaria")
        produto = Produto("  Caderno 200 folhas ", 19.9, 10, 101, cat)

        self.assertEqual(produto.nome, "Caderno 200 folhas")
        self.assertEqual(produto.preco, Decimal("19.90"))
        self.assertEqual(produto.valor_total(), Decimal("199.00"))
        self.assertFalse(produto.estoque_baixo())

    def test_validacoes_produto(self):
        cat = Categoria(1, "Papelaria")

        with self.assertRaises(ValueError):
            Produto("Caneta", 0, 5, 101, cat)

        with self.assertRaises(ValueError):
            Produto("Caneta", -2.5, 5, 101, cat)

        with self.assertRaises(ValueError):
            Produto("Caneta", True, 5, 101, cat)

        with self.assertRaises(ValueError):
            Produto("Caneta", 3.5, -1, 101, cat)

        with self.assertRaises(ValueError):
            Produto("Caneta", 3.5, 1.5, 101, cat)

        with self.assertRaises(ValueError):
            Produto("A", 3.5, 2, 101, cat)

    def test_movimentacao_estoque(self):
        cat = Categoria(2, "Informática")
        produto = Produto("Mouse USB", 45.0, 3, 201, cat)

        self.assertTrue(produto.estoque_baixo())

        produto.adicionar_estoque(4)
        self.assertEqual(produto.quantidade, 7)
        self.assertFalse(produto.estoque_baixo())

        produto.retirar_estoque(5)
        self.assertEqual(produto.quantidade, 2)
        self.assertTrue(produto.estoque_baixo())

        with self.assertRaises(ValueError):
            produto.retirar_estoque(10)

        with self.assertRaises(ValueError):
            produto.adicionar_estoque(0)


if __name__ == "__main__":
    unittest.main()
