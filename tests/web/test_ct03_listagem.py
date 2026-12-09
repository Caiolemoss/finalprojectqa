import time
import unittest

from selenium import webdriver

import massa
from config import PAUSA_FINAL
from pages.login_page import LoginPage
from pages.produtos_page import ProdutosPage


class TestCT03Listagem(unittest.TestCase):
    """UC03 - Listagem, busca e filtro de produtos pela tela.

    Os produtos são criados pela API antes do login (massa dinâmica).
    Falha conhecida (CRÍTICO) nos CT03.01, 03.03 e 03.04: o front envia o token
    sem 'Bearer', a API responde 403 e a tela nunca mostra os produtos.
    """

    def setUp(self):
        self.email, self.senha, self.token = massa.criar_usuario()
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.driver.implicitly_wait(10)

    def tearDown(self):
        time.sleep(PAUSA_FINAL)  # deixa a tela final visível antes de fechar
        self.driver.quit()
        massa.excluir_produtos_do_usuario(self.token)

    def cadastrar_dois_produtos(self):
        """Cria pela API uma camiseta (Roupas) e um boné (Acessorios)."""
        self.camiseta = massa.dados_produto(name="Camiseta QA", category="Roupas")
        self.bone = massa.dados_produto(name="Bone QA", category="Acessorios")
        massa.cadastrar_produto(self.token, self.camiseta)
        massa.cadastrar_produto(self.token, self.bone)

    def entrar(self):
        """Faz login pela tela e devolve a tela de produtos."""
        login = LoginPage(self.driver)
        login.abrir()
        login.fazer_login(self.email, self.senha)
        produtos = ProdutosPage(self.driver)
        self.assertTrue(produtos.esta_aberta(), "Não abriu a tela de produtos após o login")
        return produtos

    def test_ct03_01_listagem_igual_a_api(self):
        """Falha conhecida (CRÍTICO): a tela não lista os produtos (token sem 'Bearer')."""
        self.cadastrar_dois_produtos()
        produtos = self.entrar()

        # Integridade: a tela mostra os mesmos produtos que a API
        self.assertEqual(sorted(produtos.nomes_dos_produtos()), ["Bone QA", "Camiseta QA"])
        self.assertEqual(produtos.total_no_contador(), "2")

    def test_ct03_03_busca_por_nome(self):
        """Falha conhecida (CRÍTICO): sem listagem, a busca não encontra nada."""
        self.cadastrar_dois_produtos()
        produtos = self.entrar()
        produtos.buscar("Camiseta")

        # Só o produto buscado continua na tela
        self.assertEqual(produtos.nomes_dos_produtos(), ["Camiseta QA"])

    def test_ct03_04_filtro_por_categoria(self):
        """Falha conhecida (CRÍTICO): sem listagem, o filtro não mostra nada."""
        self.cadastrar_dois_produtos()
        produtos = self.entrar()
        produtos.filtrar_por_categoria("Roupas")

        # Só os produtos da categoria escolhida continuam na tela
        self.assertEqual(produtos.nomes_dos_produtos(), ["Camiseta QA"])

    def test_ct03_05_catalogo_vazio(self):
        produtos = self.entrar()  # usuário novo, sem nenhum produto

        # A tela abre sem erro, sem cards e com o contador zerado
        self.assertEqual(produtos.nomes_dos_produtos(), [])
        self.assertEqual(produtos.total_no_contador(), "0")


if __name__ == "__main__":
    unittest.main()
