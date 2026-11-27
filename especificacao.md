# API de disparo de e-mails

## Objetivo

API em **FastAPI** com uma única função: disparar e-mails usando `send_email_full`, do `sender_email.py`. Hospedada em VPS própria, com domínio próprio.

## Endpoint

`POST /send-email`

### Body (JSON)

```json
{
  "token": "token-secreto",
  "email": "destinatario@exemplo.com",
  "type": "success"
}
```

| Campo | Tipo | Obrigatório | Regra |
|---|---|---|---|
| `token` | string | sim | igual à variável de ambiente `API_TOKEN` |
| `email` | string | sim | e-mail válido |
| `type` | string | sim | `success` ou `error` |

## Funcionamento

1. Valida o body. Se estiver incompleto ou inválido, responde `422`.
2. Compara `token` com `API_TOKEN` usando `secrets.compare_digest`. Se for diferente, responde `401` e não envia nada.
3. Chama `send_email_full(email, type)`.
4. Responde conforme o resultado do envio.

## Respostas

O campo `message` traz o mesmo texto enviado no e-mail.

**200: e-mail enviado, `type` = `success`**

```json
{
  "sent": true,
  "message": "Senha do sistema PRODEMGE resetada com sucesso. Sua senha padrão será: SNHRCF. Para a sua segurança crie uma nova senha"
}
```

**200: e-mail enviado, `type` = `error`**

```json
{
  "sent": true,
  "message": "Cadastro não localizado no sistema. Entre em contato com o administrador através do telefone (31) 3915-7699."
}
```

**401: token inválido**

```json
{ "detail": "Token inválido." }
```

**422: body inválido** (resposta padrão do FastAPI)

**502: falha no envio**

```json
{ "sent": false, "message": "Erro ao enviar email." }
```

## Ajuste necessário no `sender_email.py`

Hoje `send_email_full` não devolve nada, então a API não saberia se o envio falhou. Ela precisa retornar o resultado de `send_email`:

```python
    if type == 'success':
        return send_email(msg_success, email)
    return send_email(msg_error, email)
```

O restante do arquivo é reaproveitado como está.

## Variáveis de ambiente (`.env`)

| Variável | Conteúdo |
|---|---|
| `API_TOKEN` | token secreto. Gerar com `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `EMAILAPP` | conta Gmail remetente |
| `GMAIL_TOKEN_PATH` | opcional, caminho do `token.json` (padrão: mesma pasta do `sender_email.py`) |

## Arquivos

```
email-api/
├── main.py            # API FastAPI
├── sender_email.py    # copiado do projeto atual, com o ajuste acima
├── token.json         # credencial do Gmail
├── .env
└── requirements.txt
```

Dependências: `fastapi`, `uvicorn`, `pydantic[email]`, `python-dotenv`, `google-api-python-client`, `google-auth`.

## Credencial do Gmail

- Gerar o `token.json` com o `gerar_token_gmail.py` do projeto atual (precisa do `credentials.json`) e copiar para a VPS.
- No Google Cloud Console, deixar a tela de consentimento OAuth **"Em produção"** antes de gerar o token. Em "Teste", ele expira em 7 dias.
- A aplicação precisa ter permissão de escrita no `token.json`, pois ele é atualizado na renovação.

## Hospedagem (VPS)

- Apontar o domínio (registro DNS tipo A) para o IP da VPS.
- Rodar o `uvicorn` apenas em `127.0.0.1:8000`, como serviço do `systemd`.
- Colocar um proxy reverso com HTTPS na frente (Caddy ou Nginx + Certbot). **HTTPS é obrigatório**, porque o token vai no body.
- Liberar no firewall somente as portas 22, 80 e 443.

## Segurança

- Nunca versionar `.env`, `token.json` ou `credentials.json`.
- Não registrar o `token` em logs.
- Limitar requisições por IP no proxy reverso.
