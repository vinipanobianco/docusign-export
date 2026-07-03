"""Executa 20 chamadas de API na sandbox para o requisito Go-Live do DocuSign."""

from docusign_esign import EnvelopesApi
from tqdm import tqdm

from export import authenticate, load_config

REQUIRED_CALLS = 20


def main() -> None:
    config = load_config()
    api_client = authenticate(config)
    envelopes_api = EnvelopesApi(api_client)
    account_id = config["DOCUSIGN_ACCOUNT_ID"]

    success = 0
    errors = 0

    for index in tqdm(range(REQUIRED_CALLS), desc="API calls Go-Live"):
        try:
            envelopes_api.list_status_changes(
                account_id,
                from_date="2000-01-01",
                count="1",
                start_position=str(index),
            )
            success += 1
        except Exception as exc:
            print(f"Erro na chamada {index + 1}: {exc}")
            errors += 1

    print(f"Chamadas bem-sucedidas: {success}/{REQUIRED_CALLS}")
    print(f"Chamadas com erro: {errors}")

    if success >= REQUIRED_CALLS:
        print("Pronto. Pode enviar o formulário Go-Live.")
    else:
        print("Ainda faltam chamadas. Rode o script novamente.")


if __name__ == "__main__":
    main()
