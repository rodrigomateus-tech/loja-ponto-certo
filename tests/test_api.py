import unittest

from fastapi.testclient import TestClient

from api.main import app, obter_repositorio
from estoque_service import EstoqueService, criar_estoque_demo


class TestApiLojaPontoCerto(unittest.TestCase):
    def setUp(self):
        self.estoque = EstoqueService()
        app.dependency_overrides[obter_repositorio] = lambda: self.estoque
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_rotas_institucionais_e_saude(self):
        r_inicio = self.client.get("/", follow_redirects=False)
        self.assertEqual(r_inicio.status_code, 307)
        self.assertEqual(r_inicio.headers["location"], "/app/")

        r_api = self.client.get("/api")
        self.assertEqual(r_api.status_code, 200)

        r_saude = self.client.get("/saude")
        self.assertEqual(r_saude.status_code, 200)
        self.assertEqual(r_saude.json()["status"], "ok")

        r_sobre = self.client.get("/sobre")
        self.assertEqual(r_sobre.status_code, 200)
        sobre = r_sobre.json()
        self.assertEqual(sobre["desenvolvedor"], "Rodrigo Mateus")
        self.assertIn("Possidônio", sobre["descricao"])
        self.assertIn("Firjan/Senai Maracanã", sobre["descricao"])

    def test_estoque_demo_preenchido(self):
        demo = criar_estoque_demo()
        self.assertGreaterEqual(len(demo.listar_categorias()), 3)
        self.assertGreaterEqual(len(demo.listar()), 8)

    def test_fluxo_completo_produto_e_resumo(self):
        criar = self.client.post(
            "/produtos",
            json={
                "codigo": 101,
                "nome": "Caderno 10 Matérias",
                "preco": 24.9,
                "quantidade": 3,
                "categoria_codigo": 1,
            },
        )
        self.assertEqual(criar.status_code, 201)
        corpo = criar.json()
        self.assertEqual(corpo["categoria"], "Papelaria")
        self.assertTrue(corpo["estoque_baixo"])

        duplicado = self.client.post(
            "/produtos",
            json={
                "codigo": 102,
                "nome": "caderno 10 matérias",
                "preco": 15.0,
                "quantidade": 5,
                "categoria_codigo": 1,
            },
        )
        self.assertEqual(duplicado.status_code, 409)

        mov_entrada = self.client.post(
            "/produtos/101/movimentacao",
            json={"tipo": "entrada", "quantidade": 7},
        )
        self.assertEqual(mov_entrada.status_code, 200)
        self.assertEqual(mov_entrada.json()["quantidade"], 10)
        self.assertFalse(mov_entrada.json()["estoque_baixo"])

        mov_saida_invalida = self.client.post(
            "/produtos/101/movimentacao",
            json={"tipo": "saida", "quantidade": 50},
        )
        self.assertEqual(mov_saida_invalida.status_code, 400)

        atualizar = self.client.put(
            "/produtos/101",
            json={
                "nome": "Caderno Capa Dura",
                "preco": 29.9,
                "quantidade": 4,
                "categoria_codigo": 1,
            },
        )
        self.assertEqual(atualizar.status_code, 200)
        self.assertEqual(atualizar.json()["nome"], "Caderno Capa Dura")

        filtrar = self.client.get("/produtos?busca=Capa&apenas_estoque_baixo=true")
        self.assertEqual(filtrar.status_code, 200)
        self.assertEqual(len(filtrar.json()), 1)

        resumo = self.client.get("/resumo")
        self.assertEqual(resumo.status_code, 200)
        self.assertEqual(resumo.json()["total_produtos"], 1)
        self.assertEqual(resumo.json()["total_unidades"], 4)
        self.assertEqual(resumo.json()["produtos_estoque_baixo"], 1)
        self.assertAlmostEqual(resumo.json()["valor_total"], 119.6)

        excluir = self.client.delete("/produtos/101")
        self.assertEqual(excluir.status_code, 204)

        buscar_apos_excluir = self.client.get("/produtos/101")
        self.assertEqual(buscar_apos_excluir.status_code, 404)

    def test_crud_categorias_pela_api(self):
        criar_cat = self.client.post(
            "/categorias",
            json={"codigo": 3, "nome": "Escritório"},
        )
        self.assertEqual(criar_cat.status_code, 201)

        listar = self.client.get("/categorias")
        self.assertEqual(listar.status_code, 200)
        self.assertEqual(len(listar.json()), 3)

        editar_cat = self.client.put(
            "/categorias/3",
            json={"nome": "Material de Escritório"},
        )
        self.assertEqual(editar_cat.status_code, 200)
        self.assertEqual(editar_cat.json()["nome"], "Material de Escritório")

        criar_prod = self.client.post(
            "/produtos",
            json={
                "codigo": 301,
                "nome": "Grampeador",
                "preco": 32.0,
                "quantidade": 8,
                "categoria_codigo": 3,
            },
        )
        self.assertEqual(criar_prod.status_code, 201)

        excluir_em_uso = self.client.delete("/categorias/3")
        self.assertEqual(excluir_em_uso.status_code, 409)

        self.client.delete("/produtos/301")
        excluir_ok = self.client.delete("/categorias/3")
        self.assertEqual(excluir_ok.status_code, 204)


if __name__ == "__main__":
    unittest.main()
