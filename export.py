"""Exporta PDFs combinados de todos os envelopes DocuSign via API oficial."""

import os
from pathlib import Path

from dotenv import load_dotenv
from docusign_esign import ApiClient, EnvelopesApi
from tqdm import tqdm

BASE_DIR = Path(__file__).resolve().parent
DOWNLOADS_DIR = BASE_DIR / "downloads"
PAGE_SIZE = "1000"


def load_config() -> dict[str, str]:
    load_dotenv(BASE_DIR / ".env")
    keys = [
        "DOCUSIGN_CLIENT_ID",
        "DOCUSIGN_USER_ID",
        "DOCUSIGN_ACCOUNT_ID",
        "DOCUSIGN_PRIVATE_KEY",
        "DOCUSIGN_BASE_URI",
        "DOCUSIGN_AUTH_SERVER",
    ]
    config = {key: os.getenv(key) for key in keys}
    missing = [key for key, value in config.items() if not value]
    if missing:
        raise SystemExit(f"Variáveis de ambiente ausentes: {', '.join(missing)}")
    return config


def read_private_key(key_path: str) -> bytes:
    path = Path(key_path)
    if not path.is_absolute():
        path = BASE_DIR / path
    if not path.is_file():
        raise SystemExit(f"Arquivo de chave privada não encontrado: {path}")
    return path.read_bytes()


def authenticate(config: dict[str, str]) -> ApiClient:
    api_client = ApiClient()
    token = api_client.request_jwt_user_token(
        client_id=config["DOCUSIGN_CLIENT_ID"],
        user_id=config["DOCUSIGN_USER_ID"],
        oauth_host_name=config["DOCUSIGN_AUTH_SERVER"],
        private_key_bytes=read_private_key(config["DOCUSIGN_PRIVATE_KEY"]),
        expires_in=3600,
    )
    api_client.host = config["DOCUSIGN_BASE_URI"]
    api_client.set_default_header("Authorization", f"Bearer {token.access_token}")
    return api_client


def list_all_envelopes(envelopes_api: EnvelopesApi, account_id: str) -> list[str]:
    envelope_ids: list[str] = []
    start_position = 0

    while True:
        result = envelopes_api.list_status_changes(
            account_id,
            from_date="2000-01-01",
            count=PAGE_SIZE,
            start_position=str(start_position),
        )

        if result.envelopes:
            envelope_ids.extend(
                envelope.envelope_id
                for envelope in result.envelopes
                if envelope.envelope_id
            )

        total_set_size = int(result.total_set_size or 0)
        if not result.envelopes or len(envelope_ids) >= total_set_size:
            break

        start_position = int(result.end_position or start_position) + 1

    return envelope_ids


def save_document(data, filepath: Path) -> None:
    if hasattr(data, "read"):
        content = data.read()
    elif isinstance(data, (bytes, bytearray)):
        content = data
    else:
        content = bytes(data)
    filepath.write_bytes(content)


def main() -> None:
    config = load_config()
    DOWNLOADS_DIR.mkdir(exist_ok=True)

    api_client = authenticate(config)
    envelopes_api = EnvelopesApi(api_client)
    account_id = config["DOCUSIGN_ACCOUNT_ID"]

    envelope_ids = list_all_envelopes(envelopes_api, account_id)
    total_found = len(envelope_ids)
    downloaded = 0
    skipped = 0
    errors = 0

    for envelope_id in tqdm(envelope_ids, desc="Downloading PDFs"):
        filepath = DOWNLOADS_DIR / f"{envelope_id}.pdf"
        if filepath.exists():
            skipped += 1
            continue

        try:
            document = envelopes_api.get_document(account_id, "combined", envelope_id)
            save_document(document, filepath)
            downloaded += 1
        except Exception:
            print(f"Erro ao baixar {envelope_id}")
            errors += 1

    print(f"Total de envelopes encontrados: {total_found}")
    print(f"Total baixados: {downloaded}")
    print(f"Total ignorados: {skipped}")
    print(f"Total com erro: {errors}")


if __name__ == "__main__":
    main()
