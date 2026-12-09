import os
from pathlib import Path

# Lê o arquivo .env (se existir) e carrega cada linha CHAVE=valor como variável de ambiente.
# Se a variável já foi definida no terminal, o valor do terminal tem prioridade.
ARQUIVO_ENV = Path(__file__).parent / ".env"
if ARQUIVO_ENV.exists():
    for linha in ARQUIVO_ENV.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#") and "=" in linha:
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip())

# Endereços do sistema em teste
URL_WEB = "https://qalojafinal.jogajuntoinstituto.org"
URL_API = "https://apipf.jogajuntoinstituto.org"

# Pasta com os arquivos usados no upload de imagem (CT02.05)
ARQUIVOS = Path(__file__).resolve().parent / "arquivos"

# Credenciais vêm do .env ou do terminal, nunca escritas no código
EMAIL = os.environ.get("LOJA_EMAIL")
SENHA = os.environ.get("LOJA_SENHA")

# Segundos que o navegador fica aberto no fim de cada teste Web, para ver o resultado
# ou gravar o vídeo. 0 = fecha na hora (padrão). Ex.: PAUSA_FINAL=5 no .env.
PAUSA_FINAL = float(os.environ.get("PAUSA_FINAL", "0"))
