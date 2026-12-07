import unittest

import requests

import massa
from config import URL_API


class TestCT03ListagemAPI(unittest.TestCase):
    """UC03 - Listagem e consulta de produtos pela API (GET /).

    A busca por nome e o filtro por categoria (CT03.03 e CT03.04) só existem
    na tela, então estão apenas em tests/web/test_ct03_listagem.py.
    """

    def setUp(self):
        # Usuário novo por teste: começa sempre com o catálogo vazio
        self.email, self.senha, self.token = massa.criar_usuario()

    def tearDown(self):
        massa.excluir_produtos_do_usuario(self.token)

    # ---------- CT03.01 ----------

    def test_ct03_01_listagem_de_produtos_do_usuario(self):
        camiseta = massa.dados_produto(category="Roupas")
        bone = massa.dados_produto(category="Acessorios")
        massa.cadastrar_produto(self.token, camiseta)
        massa.cadastrar_produto(self.token, bone)

        resposta = massa.listar_produtos(self.token)

        # Status e regra de negócio: aparecem exatamente os 2 produtos cadastrados
        self.assertEqual(resposta.status_code, 200, resposta.text)
        produtos = resposta.json()
        self.assertIsInstance(produtos, list)
        nomes = sorted(p["name"] for p in produtos)
        self.assertEqual(nomes, sorted([camiseta["name"], bone["name"]]))

        # Contrato (Swagger): campos e tipos de cada produto
        for produto in produtos:
            self.assertIsInstance(produto["idprodutos"], int)
            self.assertIsInstance(produto["name"], str)
            self.assertIsInstance(produto["description"], str)
            self.assertIsInstance(produto["price"], str)
            self.assertIsInstance(produto["category"], str)
            self.assertIsInstance(produto["shipment"], str)
            self.assertIsInstance(produto["image"], str)
            self.assertIsInstance(produto["idusuario"], int)

    def test_ct03_01_listagem_nao_mostra_produtos_de_outro_usuario(self):
        dados = massa.dados_produto()
        massa.cadastrar_produto(self.token, dados)

        # Um segundo usuário lista os produtos dele
        _, _, token_outro = massa.criar_usuario()
        resposta = massa.listar_produtos(token_outro)

        # Regra de negócio: cada usuário vê só o próprio catálogo
        self.assertEqual(resposta.status_code, 200, resposta.text)
        nomes = [p["name"] for p in resposta.json()]
        self.assertNotIn(dados["name"], nomes, "Um usuário viu o produto de outro usuário")

    # ---------- CT03.02 ----------

    def test_ct03_02_consulta_produto_por_id(self):
        """Falha conhecida: não existe GET /{id} (a API responde 404 'Cannot GET')."""
        dados = massa.dados_produto()
        massa.cadastrar_produto(self.token, dados)
        produto_id = massa.buscar_produto(self.token, dados["description"])["idprodutos"]

        resposta = requests.get(
            URL_API + "/" + str(produto_id),
            headers=massa.cabecalho(self.token),
            timeout=10,
        )

        # Esperado: a consulta por ID devolve o produto cadastrado
        self.assertEqual(resposta.status_code, 200, resposta.text)
        self.assertEqual(resposta.json()["name"], dados["name"])

    # ---------- CT03.05 ----------

    def test_ct03_05_listagem_com_catalogo_vazio(self):
        resposta = massa.listar_produtos(self.token)

        # Usuário sem produtos: 200 e lista vazia (não pode dar erro)
        self.assertEqual(resposta.status_code, 200, resposta.text)
        self.assertEqual(resposta.json(), [])


if __name__ == "__main__":
    unittest.main()
