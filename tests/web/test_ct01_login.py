import time
import unittest
import uuid

from selenium import webdriver

from config import EMAIL, PAUSA_FINAL, SENHA
from pages.login_page import LoginPage
from pages.produtos_page import ProdutosPage


class TestCT01Login(unittest.TestCase):

    def setUp(self):
        if not EMAIL or not SENHA:
            self.fail("Defina as variáveis de ambiente LOJA_EMAIL e LOJA_SENHA")
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.driver.implicitly_wait(10)

    def tearDown(self):
        time.sleep(PAUSA_FINAL)  # deixa a tela final visível antes de fechar
        self.driver.quit()

    def test_ct01_01_login_com_credenciais_validas(self):
        login = LoginPage(self.driver)
        login.abrir()
        login.fazer_login(EMAIL, SENHA)

        produtos = ProdutosPage(self.driver)
        self.assertTrue(produtos.esta_aberta(), "Não abriu a tela de produtos após o login")
        self.assertTrue(produtos.token_salvo(), "O token de autenticação não foi salvo")

    def test_ct01_02_login_senha_incorreta(self):
        """Falha conhecida: a tela não mostra mensagem de erro para senha incorreta."""
        login = LoginPage(self.driver)
        login.abrir()
        login.fazer_login(EMAIL, "senha_incorreta_123")

        # Espera um aviso aparecer (até 10s). Isso também dá tempo de um
        # eventual redirecionamento acontecer antes de conferir a URL.
        mensagem = login.mensagem_exibida()

        # Segurança: com senha errada o usuário não pode entrar
        self.assertTrue(login.esta_na_tela_de_login(), "Entrou no sistema com senha incorreta")

        # Usabilidade: o usuário precisa ser avisado do erro
        self.assertIsNotNone(mensagem, "Nenhuma mensagem de erro foi exibida na tela")

    def test_ct01_03_login_email_incorreto(self):
        """Falha conhecida: a tela não mostra mensagem de erro para e-mail não cadastrado."""
        # E-mail gerado na hora (uuid), então nunca existe no sistema
        email_inexistente = "nao_cadastrado_" + uuid.uuid4().hex[:8] + "@teste.com"
        login = LoginPage(self.driver)
        login.abrir()
        login.fazer_login(email_inexistente, SENHA)

        mensagem = login.mensagem_exibida()

        # Segurança: e-mail não cadastrado não pode entrar
        self.assertTrue(login.esta_na_tela_de_login(), "Entrou no sistema com e-mail não cadastrado")

        # Usabilidade: o usuário precisa ser avisado do erro
        self.assertIsNotNone(mensagem, "Nenhuma mensagem de erro foi exibida na tela")

    def test_ct01_04_login_campos_vazios(self):
        login = LoginPage(self.driver)
        login.abrir()
        login.fazer_login("", "")  # clica em "Iniciar sessão" sem preencher nada

        # Validação: a tela avisa que o e-mail é obrigatório
        self.assertTrue(login.validacao_email_exibida(), "Nenhuma mensagem de validação foi exibida")

        # Segurança: sem dados, o usuário não pode entrar
        self.assertTrue(login.esta_na_tela_de_login(), "Entrou no sistema com campos vazios")

    def test_ct01_05_login_com_google(self):
        """Falha conhecida: o botão não abre o login do Google (é só um submit do formulário)."""
        login = LoginPage(self.driver)
        login.abrir()
        login.clicar_entrar_com_google()

        self.assertTrue(
            login.abriu_login_do_provedor("google.com"),
            "O botão 'Entrar com o Google' não abriu a tela de login do Google",
        )

    def test_ct01_05_login_com_facebook(self):
        """Falha conhecida: o botão não abre o login do Facebook (é só um submit do formulário)."""
        login = LoginPage(self.driver)
        login.abrir()
        login.clicar_entrar_com_facebook()

        self.assertTrue(
            login.abriu_login_do_provedor("facebook.com"),
            "O botão 'Entrar com o Facebook' não abriu a tela de login do Facebook",
        )

    def test_ct01_05_google_nao_usa_email_e_senha_do_formulario(self):
        """Falha conhecida: o botão do Google envia o formulário e faz login com e-mail e senha."""
        login = LoginPage(self.driver)
        login.abrir()
        login.preencher_credenciais(EMAIL, SENHA)
        login.clicar_entrar_com_google()  # clica no Google, NÃO em "Iniciar sessão"

        self.assertFalse(
            login.entrou_no_sistema(),
            "O botão 'Entrar com o Google' fez login com o e-mail e a senha do formulário",
        )

    def test_ct01_05_facebook_nao_usa_email_e_senha_do_formulario(self):
        """Falha conhecida: o botão do Facebook envia o formulário e faz login com e-mail e senha."""
        login = LoginPage(self.driver)
        login.abrir()
        login.preencher_credenciais(EMAIL, SENHA)
        login.clicar_entrar_com_facebook()  # clica no Facebook, NÃO em "Iniciar sessão"

        self.assertFalse(
            login.entrou_no_sistema(),
            "O botão 'Entrar com o Facebook' fez login com o e-mail e a senha do formulário",
        )


if __name__ == "__main__":
    unittest.main()
