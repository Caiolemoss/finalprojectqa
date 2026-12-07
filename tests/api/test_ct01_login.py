import unittest
import uuid

import requests

from config import EMAIL, SENHA, URL_API


class TestCT01LoginAPI(unittest.TestCase):

    def setUp(self):
        if not EMAIL or not SENHA:
            self.fail("Defina as variáveis de ambiente LOJA_EMAIL e LOJA_SENHA")

    # ---------- Login (CT01.01 a CT01.04) ----------

    def test_ct01_01_login_com_credenciais_validas(self):
        resposta = requests.post(
            URL_API + "/login",
            json={"email": EMAIL, "password": SENHA},
            timeout=10,
        )

        # Status code
        self.assertEqual(resposta.status_code, 200, resposta.text)

        # Mensagem e regra de negócio: login gera token para o usuário certo
        corpo = resposta.json()
        self.assertEqual(corpo["msg"], "Usuário logado com sucesso!")
        self.assertTrue(corpo["token"], "A resposta não trouxe o token")
        self.assertEqual(corpo["user"]["email"], EMAIL)

        # Contrato (Swagger): campos e tipos da resposta
        self.assertIsInstance(corpo["token"], str)
        self.assertIsInstance(corpo["user"]["idusuarios"], int)

    def test_ct01_02_login_senha_incorreta(self):
        """Falha conhecida: BUG-002 (API retorna 200 em vez de 401)."""
        resposta = requests.post(
            URL_API + "/login",
            json={"email": EMAIL, "password": "senha_incorreta_123"},
            timeout=10,
        )

        # Regra de segurança: senha errada nunca pode gerar token
        corpo = resposta.json()
        self.assertNotIn("token", corpo, "A API gerou token com senha incorreta")

        # Comportamento esperado pela planilha: acesso negado com 401
        self.assertEqual(resposta.status_code, 401, resposta.text)

    def test_ct01_03_login_email_incorreto(self):
        """Falha conhecida: API retorna 200 em vez de 401 para e-mail não cadastrado."""
        # E-mail gerado na hora (uuid), então nunca existe no sistema
        email_inexistente = "nao_cadastrado_" + uuid.uuid4().hex[:8] + "@teste.com"
        resposta = requests.post(
            URL_API + "/login",
            json={"email": email_inexistente, "password": SENHA},
            timeout=10,
        )

        # Regra de segurança: e-mail não cadastrado nunca pode gerar token
        corpo = resposta.json()
        self.assertNotIn("token", corpo, "A API gerou token para e-mail não cadastrado")

        # Comportamento esperado pela planilha: acesso negado com 401
        self.assertEqual(resposta.status_code, 401, resposta.text)

    def test_ct01_04_login_campos_vazios(self):
        """Falha conhecida: API retorna 200 em vez de 400 para campos vazios."""
        resposta = requests.post(
            URL_API + "/login",
            json={"email": "", "password": ""},
            timeout=10,
        )

        # Regra de segurança: sem dados, nunca pode gerar token
        corpo = resposta.json()
        self.assertNotIn("token", corpo, "A API gerou token com campos vazios")

        # Comportamento esperado pela planilha: erro de validação com 400
        self.assertEqual(resposta.status_code, 400, resposta.text)

    # ---------- Token (CT01.06 a CT01.08) ----------
    # O CT01.05 (Google/Facebook) só existe na Web.
    # Rota protegida usada nos testes: GET / (lista os produtos do usuário).

    def test_ct01_06_geracao_e_validacao_de_token(self):
        # 1) Geração: o login devolve um token no formato JWT
        login = requests.post(
            URL_API + "/login",
            json={"email": EMAIL, "password": SENHA},
            timeout=10,
        )
        self.assertEqual(login.status_code, 200, login.text)
        token = login.json()["token"]
        # Um JWT tem 3 partes separadas por ponto: cabeçalho.dados.assinatura
        self.assertEqual(len(token.split(".")), 3, "O token não está no formato JWT")

        # 2) Validação: o token dá acesso à rota protegida
        resposta = requests.get(
            URL_API + "/",
            headers={"Authorization": "Bearer " + token},
            timeout=10,
        )
        self.assertEqual(resposta.status_code, 200, resposta.text)
        # Contrato: a rota devolve uma lista de produtos (pode estar vazia)
        self.assertIsInstance(resposta.json(), list)

    def test_ct01_07_listar_produtos_sem_token(self):
        """Falha conhecida: API retorna 403 em vez de 401 sem token."""
        resposta = requests.get(URL_API + "/", timeout=10)

        # Segurança: sem token, a rota não pode liberar os dados
        self.assertNotEqual(resposta.status_code, 200, "A rota protegida liberou acesso sem token")

        # Comportamento esperado pela planilha: não autenticado = 401
        self.assertEqual(resposta.status_code, 401, resposta.text)

    def test_ct01_07_excluir_produto_sem_token(self):
        """Falha conhecida (CRÍTICO): DELETE sem token responde 'Produto deletado com sucesso!'."""
        # ID 0 não existe, então nenhum produto real é apagado
        resposta = requests.delete(URL_API + "/0", timeout=10)

        # Segurança: sem token, a exclusão não pode ser aceita
        self.assertNotEqual(
            resposta.status_code, 200,
            "A API aceitou exclusão sem token: " + resposta.text,
        )

        # Comportamento esperado pela planilha: não autenticado = 401
        self.assertEqual(resposta.status_code, 401, resposta.text)

    def test_ct01_08_token_invalido(self):
        """Falha conhecida: API retorna 403 em vez de 401 para token inválido."""
        resposta = requests.get(
            URL_API + "/",
            headers={"Authorization": "Bearer token_invalido_123"},
            timeout=10,
        )

        # Segurança: token falso não pode dar acesso
        self.assertNotEqual(resposta.status_code, 200, "A rota protegida aceitou um token falso")

        # Comportamento esperado pela planilha: não autenticado = 401
        self.assertEqual(resposta.status_code, 401, resposta.text)


if __name__ == "__main__":
    unittest.main()
