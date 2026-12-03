import os
import secrets
import sys
from pathlib import Path


GATEWAY_ENV = Path(__file__).resolve().parents[1] / "litellm-gateway" / ".env"


def main() -> int:
    contents = (
        f"LITELLM_MASTER_KEY=sk-{secrets.token_hex(32)}\n"
        f"LITELLM_SALT_KEY=sk-{secrets.token_hex(32)}\n"
        f"POSTGRES_PASSWORD={secrets.token_hex(24)}\n"
    )

    try:
        file_descriptor = os.open(
            GATEWAY_ENV,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            0o600,
        )
    except FileExistsError:
        print(
            f"Gateway .env already exists at {GATEWAY_ENV}; keep its keys.",
            file=sys.stderr,
        )
        return 1

    with os.fdopen(file_descriptor, "w", encoding="utf-8") as env_file:
        env_file.write(contents)

    print(f"Generated gateway keys in {GATEWAY_ENV}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())