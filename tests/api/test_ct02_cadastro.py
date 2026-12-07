import unittest

import massa


class TestCT02CadastroAPI(unittest.TestCase):
    """UC02 - Cadastro de produto pela API (POST / em multipart/form-data)."""

    @classmethod
    def setUpClass(cls):
        # Um usuário novo para a classe toda: os produtos criados são só dele
        cls.email, cls.senha, cls.token = massa.criar_usuario()

    def tearDown(self):
        # Limpeza: apaga apenas os produtos deste usuário de teste
        massa.excluir_produtos_do_usuario(self.token)

    def assertProdutoNaoFoiSalvo(self, dados):
        """Regra de negócio: dado inválido não pode virar produto no catálogo."""
        salvo = massa.buscar_produto(self.token, dados["description"])
        self.assertIsNone(salvo, "A API salvou o produto com dado inválido")

    # ---------- CT02.01 ----------

    def test_ct02_01_cadastro_valido_e_persistencia(self):
        dados = massa.dados_produto()
        resposta = massa.cadastrar_produto(self.token, dados)

        # Status e mensagem
        self.assertEqual(resposta.status_code, 200, resposta.text)
        self.assertEqual(resposta.json(), "Produto cadastrado com sucesso!")

        # Persistência: o produto aparece na listagem com os mesmos dados
        produto = massa.buscar_produto(self.token, dados["description"])
        self.assertIsNotNone(produto, "O produto não apareceu na listagem (GET /)")
        self.assertEqual(produto["name"], dados["name"])
        self.assertEqual(produto["category"], dados["category"])
        self.assertEqual(float(produto["price"]), 25.5)
        self.assertEqual(float(produto["shipment"]), 7)

        # Contrato (Swagger): campos e tipos
        self.assertIsInstance(produto["idprodutos"], int)
        self.assertIsInstance(produto["price"], str)
        self.assertIsInstance(produto["shipment"], str)
        self.assertIsInstance(produto["image"], str)
        self.assertIsInstance(produto["idusuario"], int)

    # ---------- CT02.02 ----------

    def test_ct02_02_cadastro_sem_nome(self):
        """Falha conhecida: produto sem nome é salvo com 200 (esperado 400)."""
        dados = massa.dados_produto(name="")
        resposta = massa.cadastrar_produto(self.token, dados)
        self.assertProdutoNaoFoiSalvo(dados)
        self.assertEqual(resposta.status_code, 400, resposta.text)

    def test_ct02_02_cadastro_sem_descricao(self):
        """Falha conhecida: produto sem descrição é salvo com 200 (esperado 400)."""
        dados = massa.dados_produto(description="")
        resposta = massa.cadastrar_produto(self.token, dados)
        # Sem descrição não dá para achar pela descrição: confere se a lista ficou vazia
        self.assertEqual(massa.listar_produtos(self.token).json(), [], "A API salvou o produto sem descrição")
        self.assertEqual(resposta.status_code, 400, resposta.text)

    def test_ct02_02_cadastro_sem_categoria(self):
        """Falha conhecida: produto sem categoria é salvo com 200 (esperado 400)."""
        dados = massa.dados_produto(category="")
        resposta = massa.cadastrar_produto(self.token, dados)
        self.assertProdutoNaoFoiSalvo(dados)
        self.assertEqual(resposta.status_code, 400, resposta.text)

    # ---------- CT02.03 ----------

    def test_ct02_03_preco_negativo(self):
        """Falha conhecida: preço -10 é salvo com 200 (esperado 400)."""
        dados = massa.dados_produto(price="-10")
        resposta = massa.cadastrar_produto(self.token, dados)
        self.assertProdutoNaoFoiSalvo(dados)
        self.assertEqual(resposta.status_code, 400, resposta.text)

    def test_ct02_03_preco_texto(self):
        """Falha conhecida: preço em texto retorna 500 'Erro ao fazer login' (esperado 400)."""
        dados = massa.dados_produto(price="abc")
        resposta = massa.cadastrar_produto(self.token, dados)
        self.assertProdutoNaoFoiSalvo(dados)
        self.assertEqual(resposta.status_code, 400, resposta.text)

    # ---------- CT02.04 ----------

    def test_ct02_04_frete_negativo(self):
        """Falha conhecida: frete -5 é salvo com 200 (esperado 400)."""
        dados = massa.dados_produto(shipment="-5")
        resposta = massa.cadastrar_produto(self.token, dados)
        self.assertProdutoNaoFoiSalvo(dados)
        self.assertEqual(resposta.status_code, 400, resposta.text)

    def test_ct02_04_frete_texto(self):
        """Falha conhecida: frete em texto retorna 500 'Erro ao fazer login' (esperado 400)."""
        dados = massa.dados_produto(shipment="abc")
        resposta = massa.cadastrar_produto(self.token, dados)
        self.assertProdutoNaoFoiSalvo(dados)
        self.assertEqual(resposta.status_code, 400, resposta.text)

    # ---------- CT02.05 ----------

    def test_ct02_05_upload_de_imagem_png(self):
        dados = massa.dados_produto()
        resposta = massa.cadastrar_produto(self.token, dados, massa.IMAGEM_VALIDA, "image/png")
        self.assertEqual(resposta.status_code, 200, resposta.text)

        # O produto foi salvo com a referência da imagem preenchida
        produto = massa.buscar_produto(self.token, dados["description"])
        self.assertIsNotNone(produto, "O produto com imagem não foi salvo")
        self.assertTrue(produto["image"], "O campo image veio vazio")

    def test_ct02_05_upload_de_arquivo_que_nao_e_imagem(self):
        """Falha conhecida: arquivo .txt é aceito como imagem com 200 (esperado 400)."""
        dados = massa.dados_produto()
        resposta = massa.cadastrar_produto(self.token, dados, massa.ARQUIVO_TEXTO, "text/plain")
        self.assertProdutoNaoFoiSalvo(dados)
        self.assertEqual(resposta.status_code, 400, resposta.text)

    def test_ct02_05_cadastro_sem_imagem(self):
        """Falha conhecida: sem imagem retorna 500 'Erro ao fazer login' (esperado 400)."""
        dados = massa.dados_produto()
        resposta = massa.cadastrar_produto(self.token, dados, arquivo=None)
        self.assertProdutoNaoFoiSalvo(dados)
        self.assertEqual(resposta.status_code, 400, resposta.text)


if __name__ == "__main__":
    unittest.main()
