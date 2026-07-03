# docusign-export

Ferramenta em Python para exportar em massa os PDFs combinados de envelopes DocuSign via API oficial ([docusign-esign](https://github.com/docusign/docusign-esign-python-client)).

Autentica com **JWT**, lista todos os envelopes da conta e salva cada contrato em `downloads/<envelope_id>.pdf`.

## Requisitos

- Python 3.12+
- Conta [DocuSign Developer](https://developers.docusign.com/) (sandbox)
- Para uso em **produção**: conta paga + processo [Go-Live](https://developers.docusign.com/docs/esign-rest-api/go-live/) concluído

## Estrutura do projeto

```
docusign-export/
├── export.py           # Exporta PDFs combinados de todos os envelopes
├── go_live_calls.py    # Auxiliar: 20 chamadas de API para o Go-Live
├── requirements.txt
├── .env.example        # Modelo de variáveis de ambiente
├── private.key         # Chave RSA (não versionada — você gera localmente)
└── downloads/          # PDFs exportados (não versionados)
```

## Configuração no DocuSign

### 1. Criar a Integration Key (sandbox)

1. Acesse [Apps and Keys](https://admindemo.docusign.com/) na conta **developer**.
2. Crie um app e anote a **Integration Key** (Client ID).
3. Em **Authentication**, gere um par RSA e baixe a chave **privada** → salve como `private.key` na raiz do projeto.
4. Adicione o Redirect URI: `https://www.docusign.com`

### 2. Obter os IDs

Na página **Apps and Keys** → **My Account Information**:

| Variável `.env`        | Campo DocuSign      |
|------------------------|---------------------|
| `DOCUSIGN_USER_ID`     | User ID             |
| `DOCUSIGN_ACCOUNT_ID`  | API Account ID      |
| `DOCUSIGN_BASE_URI`    | Account Base URI + `/restapi` |

**Sandbox:**

```
DOCUSIGN_BASE_URI=https://demo.docusign.net/restapi
DOCUSIGN_AUTH_SERVER=account-d.docusign.com
```

**Produção** (após Go-Live — o host pode variar, ex.: `na1`, `na3`, `eu`):

```
DOCUSIGN_BASE_URI=https://<seu-host>.docusign.net/restapi
DOCUSIGN_AUTH_SERVER=account.docusign.com
```

### 3. Consentimento JWT (uma vez por usuário/ambiente)

Substitua `{CLIENT_ID}` pelo valor de `DOCUSIGN_CLIENT_ID`:

**Sandbox:**

```
https://account-d.docusign.com/oauth/auth?response_type=code&scope=signature%20impersonation&client_id={CLIENT_ID}&redirect_uri=https://www.docusign.com
```

**Produção:**

```
https://account.docusign.com/oauth/auth?response_type=code&scope=signature%20impersonation&client_id={CLIENT_ID}&redirect_uri=https://www.docusign.com
```

Faça login com o usuário cujo **User ID** está no `.env` e clique em **Allow**.

### 4. Go-Live (somente para produção)

A API **não funciona na conta real** até a Integration Key ser promovida:

1. Execute `python go_live_calls.py` na sandbox (20 chamadas bem-sucedidas).
2. Em Apps and Keys → **Actions** → **Go Live** → preencha o formulário.
3. Informe o **Production API Account ID** da conta real.
4. Aguarde aprovação (status **Live**).
5. Atualize o `.env` com os valores de produção.
6. Conceda o consentimento JWT novamente no ambiente de produção.

## Instalação

```bash
git clone https://github.com/<seu-usuario>/docusign-export.git
cd docusign-export

python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# Edite .env com suas credenciais e coloque private.key na raiz do projeto
```

## Uso

### Exportar todos os contratos

```bash
python export.py
```

O script:

1. Autentica via JWT
2. Lista todos os envelopes (`list_status_changes`, desde `2000-01-01`, com paginação)
3. Baixa o PDF combinado de cada envelope (`get_document` com `combined`)
4. Salva em `downloads/<envelope_id>.pdf`
5. Ignora arquivos que já existem
6. Exibe barra de progresso e resumo final

Exemplo de saída:

```
Downloading PDFs: 100%|██████████| 287/287
Total de envelopes encontrados: 287
Total baixados: 150
Total ignorados: 135
Total com erro: 2
```

### Preparar chamadas para o Go-Live

```bash
python go_live_calls.py
```

Executa 20 chamadas `list_status_changes` na sandbox, requisito do processo Go-Live.

## Segurança

**Nunca commite** estes arquivos:

- `.env`
- `private.key`
- PDFs em `downloads/`

Eles já estão listados no `.gitignore`. Em caso de vazamento, revogue a chave em Apps and Keys e gere um novo par RSA.

## Referências

- [DocuSign eSignature REST API](https://developers.docusign.com/docs/esign-rest-api/)
- [Autenticação JWT](https://developers.docusign.com/platform/auth/jwt/)
- [Go-Live](https://developers.docusign.com/docs/esign-rest-api/go-live/)
- [listStatusChanges](https://developers.docusign.com/docs/esign-rest-api/reference/envelopes/envelopes/liststatuschanges/)
- [getDocument](https://developers.docusign.com/docs/esign-rest-api/reference/envelopes/envelopedocuments/get/)

## Licença

Uso livre. Sem garantias.
