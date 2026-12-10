# Projeto de automação QA no VS Code com Claude Code

Dec 4, 2026 · @Caio Lemos

## Por que usar VS Code com Claude Code na automação

Vale a pena para a parte de automação (API com requests e Web com Selenium), porque o ciclo "rodar → erro → corrigir" fica muito mais rápido.

- **Trabalha direto nos arquivos do projeto:** cria pastas, escreve o Page Object e o teste, sem copiar e colar do chat.
- **Roda o `pytest` no seu computador e lê o erro na hora:** no chat é preciso rodar, copiar o erro e mandar de volta.
- **Ajuda com Git e GitHub:** criar o repositório, fazer commits e montar o README, que também são entregáveis.

## O que continua no chat do Claude

Testes manuais, vídeos, prints, planilha de bugs no Google Sheets, revisão do plano de testes e o pitch seguem no chat. Lá o Claude acessa o navegador, o Google Drive e edita vídeo.

## Três cuidados

1. **O Claude Code não conhece o que foi feito no chat.** Leve o contexto num arquivo `CLAUDE.md` na raiz do projeto, que ele lê automaticamente: URLs, descobertas (as rotas protegidas exigem `Authorization: Bearer <token>`), IDs da planilha do grupo e bugs já registrados.
2. **Entenda o que ele escreve.** O código será apresentado e defendido no pitch. Peça para ele explicar cada arquivo e leia as alterações antes de aceitar.
3. **A senha fica no `.env`, que está no `.gitignore`.** Não cole a senha no chat do Claude Code e confira que o `.env` não sobe para o GitHub.

## Próximo passo

- [ ] Criar o `CLAUDE.md` com o contexto do projeto (objetivo do trabalho, URLs, rotas da API, padrão de nomes dos testes, o que já foi feito e o que falta) e colocá-lo na raiz do projeto antes de começar no VS Code.
