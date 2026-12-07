from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import URL_WEB


class LoginPage:
    """Tela de login do painel administrativo."""

    CAMPO_EMAIL = (By.NAME, "email")
    CAMPO_SENHA = (By.NAME, "password")
    BOTAO_ENTRAR = (By.XPATH, "//button[normalize-space()='Iniciar sessão']")
    BOTAO_GOOGLE = (By.XPATH, "//button[normalize-space()='Entrar com o Google']")
    BOTAO_FACEBOOK = (By.XPATH, "//button[normalize-space()='Entrar com o Facebook']")
    # Os avisos do site (toasts) aparecem num elemento com role="status"
    AVISO = (By.CSS_SELECTOR, "[role='status']")
    # Mensagem que aparece embaixo do campo e-mail quando ele está vazio ou inválido
    VALIDACAO_EMAIL = (By.XPATH, "//*[normalize-space()='Digite um e-mail válido']")

    def __init__(self, driver):
        self.driver = driver

    def abrir(self):
        self.driver.get(URL_WEB + "/")

    def preencher_credenciais(self, email, senha):
        self.driver.find_element(*self.CAMPO_EMAIL).send_keys(email)
        self.driver.find_element(*self.CAMPO_SENHA).send_keys(senha)

    def fazer_login(self, email, senha):
        self.preencher_credenciais(email, senha)
        self.driver.find_element(*self.BOTAO_ENTRAR).click()

    def mensagem_exibida(self):
        # find_elements espera até 10s (implicitly_wait) por um aviso.
        # Se nenhum aparecer, retorna lista vazia em vez de dar erro.
        avisos = self.driver.find_elements(*self.AVISO)
        if avisos:
            return avisos[0].text
        return None

    def validacao_email_exibida(self):
        # Mesmo esquema da mensagem_exibida: lista vazia se não aparecer
        return len(self.driver.find_elements(*self.VALIDACAO_EMAIL)) > 0

    def clicar_entrar_com_google(self):
        self.driver.find_element(*self.BOTAO_GOOGLE).click()

    def clicar_entrar_com_facebook(self):
        self.driver.find_element(*self.BOTAO_FACEBOOK).click()

    def abriu_login_do_provedor(self, dominio):
        # O esperado é abrir a tela de login do provedor (ex.: "google.com"),
        # na mesma aba (URL muda) ou numa janela nova (popup). Espera até 10s.
        try:
            WebDriverWait(self.driver, 10).until(
                EC.any_of(
                    EC.url_contains(dominio),
                    EC.number_of_windows_to_be(2),
                )
            )
            return True
        except TimeoutException:
            return False

    def entrou_no_sistema(self):
        # Espera até 10s a URL mudar para /products (tela após o login)
        try:
            WebDriverWait(self.driver, 10).until(EC.url_contains("/products"))
            return True
        except TimeoutException:
            return False

    def esta_na_tela_de_login(self):
        return "/products" not in self.driver.current_url
