import time
import unittest

from selenium import webdriver

import massa
from config import PAUSA_FINAL
from pages.login_page import LoginPage
from pages.produtos_page import ProdutosPage


class TestCT02Cadastro(unittest.TestCase):
    """UC02 - Cadastro de produto pela tela (formulário "Cadastro de produto")."""

    def setUp(self):
        # Usuário novo (criado pela API) e login pela tela
        self.email, self.senha, self.token = massa.criar_usuario()
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.driver.implicitly_wait(10)

        login = LoginPage(self.driver)
        login.abrir()
        login.fazer_login(self.email, self.senha)
        self.produtos = ProdutosPage(self.driver)
        self.assertTrue(self.produtos.esta_aberta(), "Não abriu a tela de produtos após o login")
        self.produtos.abrir_formulario()

    def tearDown(self):
        time.sleep(PAUSA_FINAL)  # deixa a tela final visível antes de fechar
        self.driver.quit()
        massa.excluir_produtos_do_usuario(self.token)

    def test_ct02_01_cadastro_valido_e_persistencia(self):
        """Falha conhecida (CRÍTICO): o front envia o token sem 'Bearer', a API recusa (403)."""
        dados = massa.dados_produto()
        self.produtos.preencher_formulario(
            dados["name"], dados["description"], "Roupas", "5990", massa.IMAGEM_VALIDA, "10"
        )
        self.produtos.enviar_formulario()

        # A tela confirma o cadastro
        self.assertTrue(
            self.produtos.aviso_exibido("Produto enviado com sucesso!"),
            "A tela não mostrou o aviso 'Produto enviado com sucesso!'",
        )
        # Persistência: o produto foi gravado na API e aparece na lista da tela
        self.assertIsNotNone(massa.buscar_produto(self.token, dados["description"]), "O produto não foi salvo")
        self.assertIn(dados["name"], self.produtos.nomes_dos_produtos())

    def test_ct02_02_campos_obrigatorios_vazios(self):
        self.produtos.enviar_formulario()  # envia o formulário sem preencher nada

        # Validação: a tela avisa cada campo obrigatório
        mensagens = self.produtos.mensagens_de_validacao()
        self.assertIn("Preencha o campo Nome", mensagens)
        self.assertIn("Descrição do produto necessaria.", mensagens)
        self.assertIn("Defina o valor do frete.", mensagens)
        self.assertIn("Image is required.", mensagens)

        # Regra de negócio: nada foi salvo
        self.assertEqual(massa.listar_produtos(self.token).json(), [])

    def test_ct02_03_preco_invalido(self):
        """Falha conhecida: o campo preço não tem validação na tela."""
        dados = massa.dados_produto()
        self.produtos.preencher_formulario(
            dados["name"], dados["description"], "Roupas", "abc", massa.IMAGEM_VALIDA, "10"
        )
        self.produtos.enviar_formulario()

        # Esperado: uma mensagem de validação para o preço inválido
        self.assertTrue(self.produtos.mensagens_de_validacao(), "Nenhuma mensagem de validação para preço inválido")

    def test_ct02_04_frete_invalido(self):
        """Falha conhecida: o campo frete só valida se está vazio (aceita negativo)."""
        dados = massa.dados_produto()
        self.produtos.preencher_formulario(
            dados["name"], dados["description"], "Roupas", "5990", massa.IMAGEM_VALIDA, "-5"
        )
        self.produtos.enviar_formulario()

        # Esperado: uma mensagem de validação para o frete negativo
        self.assertTrue(self.produtos.mensagens_de_validacao(), "Nenhuma mensagem de validação para frete negativo")

    def test_ct02_05_upload_de_arquivo_que_nao_e_imagem(self):
        dados = massa.dados_produto()
        self.produtos.preencher_formulario(
            dados["name"], dados["description"], "Roupas", "5990", massa.ARQUIVO_TEXTO, "10"
        )
        self.produtos.enviar_formulario()

        # Validação: a tela só aceita imagens .jpg, .jpeg, .png e .webp
        self.assertIn(".jpg, .jpeg, .png and .webp files are accepted.", self.produtos.mensagens_de_validacao())
        # Regra de negócio: nada foi salvo
        self.assertIsNone(massa.buscar_produto(self.token, dados["description"]))


if __name__ == "__main__":
    unittest.main()
