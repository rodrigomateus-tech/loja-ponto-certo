class Categoria:
    def __init__(self, codigo, nome, descricao=""):
        if type(codigo) is not int or codigo <= 0:
            raise ValueError("O código da categoria deve ser um inteiro positivo")

        nome_limpo = str(nome).strip() if nome is not None else ""
        if len(nome_limpo) < 2:
            raise ValueError("O nome da categoria precisa de pelo menos 2 caracteres")

        self.codigo = codigo
        self.nome = nome_limpo
        self.descricao = str(descricao).strip() if descricao is not None else ""

    def exibir(self):
        return f"{self.codigo} - {self.nome}"
