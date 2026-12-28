"""Central typed configuration so paths aren't hard-coded.

Downstream modules import the module-level ``settings`` singleton rather than
repeating path strings. Override any field via an ``FT_``-prefixed environment
variable (e.g. ``FT_DB_PATH``) or a local ``.env`` file.
"""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    db_path: Path = Path("data/fortuneteller.duckdb")
    seed_dir: Path = Path("data/seed")
    schema_path: Path = Path("schema.sql")
    # Replies from slow outside sources that no longer change; ignored by git.
    cache_dir: Path = Path("data/cache")
    # Rung 4's log of live calls; committed, unlike the store.
    calls_path: Path = Path("data/calls.csv")
    # Step 12's guesses, one file per player and day, each added through a pull request.
    guesses_dir: Path = Path("data/guesses")
    # Step 18's triggers, one file per pull request, and the log of their answers.
    triggers_dir: Path = Path("data/triggers")
    trigger_log_path: Path = Path("data/trigger-log.csv")
    # The scoreboard's data and page, written by `scoreboard` and served by GitHub Pages.
    scoreboard_dir: Path = Path("docs/scoreboard")
    # SecretStr so the value cannot print itself in a traceback or repr; read it with
    # .get_secret_value() at the call site.
    fred_api_key: SecretStr | None = None
    eia_api_key: SecretStr | None = None
    # Seconds to wait for a store another process holds; 0 fails at once. The jobs wait 30 minutes.
    db_wait: float = 0

    # A checkout's .env may hold other tools' keys too; they are not this program's (step 58).
    model_config = SettingsConfigDict(env_prefix="FT_", env_file=".env", extra="ignore")


settings = Settings()
