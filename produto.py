from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from categoria import Categoria


class Produto:
    def __init__(self, nome, preco, quantidade, codigo, categoria):
        if type(codigo) is not int or codigo <= 0:
            raise ValueError("O código do produto deve ser um inteiro positivo")

        if not isinstance(categoria, Categoria):
            raise ValueError("Categoria inválida")

        self._nome = ""
        self._preco = Decimal("0.00")
        self._quantidade = 0

        self.codigo = codigo
        self.categoria = categoria
        self.nome = nome
        self.preco = preco
        self._validar_quantidade(quantidade)
        self._quantidade = quantidade

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, novo_nome):
        texto = str(novo_nome).strip() if novo_nome is not None else ""
        if len(texto) < 2:
            raise ValueError("O nome do produto precisa de pelo menos 2 caracteres")
        self._nome = texto

    @property
    def preco(self):
        return self._preco

    @preco.setter
    def preco(self, novo_preco):
        if isinstance(novo_preco, bool):
            raise ValueError("Preço inválido")
        try:
            valor = Decimal(str(novo_preco))
        except (InvalidOperation, ValueError, TypeError) as erro:
            raise ValueError("Preço inválido") from erro

        if not valor.is_finite() or valor <= 0:
            raise ValueError("O preço deve ser maior que zero")

        self._preco = valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def quantidade(self):
        return self._quantidade

    def _validar_quantidade(self, quantidade):
        if type(quantidade) is not int:
            raise ValueError("Quantidade deve ser um número inteiro")
        if quantidade < 0:
            raise ValueError("Quantidade não pode ser negativa")

    def adicionar_estoque(self, quantidade):
        self._validar_quantidade(quantidade)
        if quantidade == 0:
            raise ValueError("Entrada deve ser maior que zero")
        self._quantidade += quantidade

    def retirar_estoque(self, quantidade):
        self._validar_quantidade(quantidade)
        if quantidade == 0:
            raise ValueError("Saída deve ser maior que zero")
        if quantidade > self._quantidade:
            raise ValueError("Estoque insuficiente")
        self._quantidade -= quantidade

    def estoque_baixo(self, limite=5):
        return self._quantidade <= limite

    def valor_total(self):
        return (self._preco * self._quantidade).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
