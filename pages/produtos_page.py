from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class ProdutosPage:
    """Tela de produtos (Backoffice), aberta depois do login."""

    TITULO = (By.XPATH, "//h1[contains(., 'Backoffice JogaJunto')]")

    # Listagem (CT03)
    BUSCA = (By.ID, "use-autocomplete")  # campo "Pesquisar um produto"
    CONTADOR = (By.XPATH, "//h2[contains(., 'Produtos')]/span")  # número ao lado de "Produtos"
    # Cada card tem o nome num h1 seguido da descrição num span
    NOMES_DOS_CARDS = (By.XPATH, "//h1[following-sibling::span]")

    # Formulário "Cadastro de produto" (CT02)
    BOTAO_ADICIONAR = (By.XPATH, "//button[normalize-space()='Adicionar']")
    CAMPO_NOME = (By.NAME, "name")
    CAMPO_DESCRICAO = (By.NAME, "description")
    CAMPO_PRECO = (By.NAME, "price")
    CAMPO_IMAGEM = (By.NAME, "image")  # input type="file"
    CAMPO_FRETE = (By.NAME, "shipment")
    BOTAO_ENVIAR = (By.XPATH, "//button[normalize-space()='ENVIAR NOVO PRODUTO']")
    # Mensagens de validação aparecem em <p> dentro do formulário (só as que têm texto)
    MENSAGENS_VALIDACAO = (By.XPATH, "//form//p[normalize-space()]")

    def __init__(self, driver):
        self.driver = driver

    def esta_aberta(self):
        # Espera até 10s a URL mudar para /products e confere o título da tela
        WebDriverWait(self.driver, 10).until(EC.url_contains("/products"))
        return self.driver.find_element(*self.TITULO).is_displayed()

    def token_salvo(self):
        # O front guarda o token JWT retornado pela API no localStorage
        return self.driver.execute_script("return localStorage.getItem('jwt')")

    # ---------- Cadastro (CT02) ----------

    def abrir_formulario(self):
        self.driver.find_element(*self.BOTAO_ADICIONAR).click()

    def preencher_formulario(self, nome, descricao, categoria, preco, imagem, frete):
        # Campo deixado vazio ("") não é preenchido, para testar a validação
        if nome:
            self.driver.find_element(*self.CAMPO_NOME).send_keys(nome)
        if descricao:
            self.driver.find_element(*self.CAMPO_DESCRICAO).send_keys(descricao)
        if categoria:
            # Categoria é um botão de opção: clica no rótulo com o texto
            self.driver.find_element(By.XPATH, "//label[span[normalize-space()='" + categoria + "']]").click()
        if preco:
            self.driver.find_element(*self.CAMPO_PRECO).send_keys(preco)
        if imagem:
            # Campo de arquivo: o Selenium envia o caminho completo do arquivo
            self.driver.find_element(*self.CAMPO_IMAGEM).send_keys(imagem)
        if frete:
            self.driver.find_element(*self.CAMPO_FRETE).send_keys(frete)

    def enviar_formulario(self):
        self.driver.find_element(*self.BOTAO_ENVIAR).click()

    def mensagens_de_validacao(self):
        # find_elements espera até 10s (implicitly_wait). Lista vazia se nada aparecer.
        return [p.text for p in self.driver.find_elements(*self.MENSAGENS_VALIDACAO)]

    def aviso_exibido(self, texto):
        # Espera até 10s um aviso com esse texto. Procura pelo texto porque o
        # aviso do login ("logado com sucesso") ainda pode estar na tela.
        avisos = self.driver.find_elements(By.XPATH, "//*[@role='status'][normalize-space()='" + texto + "']")
        return len(avisos) > 0

    # ---------- Listagem, busca e filtro (CT03) ----------

    def nomes_dos_produtos(self):
        # Lista vazia se nenhum card aparecer em até 10s
        return [h1.text for h1 in self.driver.find_elements(*self.NOMES_DOS_CARDS)]

    def total_no_contador(self):
        return self.driver.find_element(*self.CONTADOR).text.strip()

    def buscar(self, texto):
        self.driver.find_element(*self.BUSCA).send_keys(texto)

    def filtrar_por_categoria(self, categoria):
        # Itens do menu "Categorias:" (Todos, Roupas, Calçados, Acessórios)
        self.driver.find_element(By.XPATH, "//li[normalize-space()='" + categoria + "']").click()
