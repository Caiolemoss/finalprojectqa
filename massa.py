"""Massa de dados dinâmica: cria usuários e produtos próprios para cada teste.

Assim os testes não dependem de dados fixos e não mexem nos dados das outras squads.
"""
import uuid

import requests

from config import ARQUIVOS, URL_API

IMAGEM_VALIDA = str(ARQUIVOS / "produto.png")
ARQUIVO_TEXTO = str(ARQUIVOS / "nao_e_imagem.txt")


def criar_usuario():
    """Cadastra um usuário novo pela API e devolve (email, senha, token)."""
    email = "qa_" + uuid.uuid4().hex[:10] + "@teste.com"
    senha = "Senha@123"
    requests.post(URL_API + "/register", json={"email": email, "password": senha}, timeout=10)
    login = requests.post(URL_API + "/login", json={"email": email, "password": senha}, timeout=10)
    return email, senha, login.json()["token"]


def cabecalho(token):
    """Header de autenticação no formato que a API exige."""
    return {"Authorization": "Bearer " + token}


def dados_produto(**alteracoes):
    """Dados de um produto válido. Use alteracoes para trocar algum campo, ex.: price="-10"."""
    marca = uuid.uuid4().hex[:8]  # deixa nome e descrição únicos
    dados = {
        "name": "Produto QA " + marca,
        "description": "Descricao QA " + marca,
        "price": "25.5",
        "category": "Roupas",
        "shipment": "7",
    }
    dados.update(alteracoes)
    return dados


def cadastrar_produto(token, dados, arquivo=IMAGEM_VALIDA, tipo="image/png"):
    """POST / em multipart (campos + arquivo). arquivo=None envia sem imagem."""
    if arquivo is None:
        return requests.post(URL_API + "/", headers=cabecalho(token), data=dados, timeout=10)
    with open(arquivo, "rb") as f:
        arquivos = {"image": (arquivo.split("\\")[-1].split("/")[-1], f, tipo)}
        return requests.post(URL_API + "/", headers=cabecalho(token), data=dados, files=arquivos, timeout=10)


def listar_produtos(token):
    """GET / (produtos do usuário dono do token)."""
    return requests.get(URL_API + "/", headers=cabecalho(token), timeout=10)


def buscar_produto(token, descricao):
    """Procura na listagem o produto com essa descrição. Devolve o dicionário ou None."""
    for produto in listar_produtos(token).json():
        if produto["description"] == descricao:
            return produto
    return None


def excluir_produtos_do_usuario(token):
    """Limpeza: apaga só os produtos do próprio usuário de teste."""
    for produto in listar_produtos(token).json():
        requests.delete(URL_API + "/" + str(produto["idprodutos"]), headers=cabecalho(token), timeout=10)
