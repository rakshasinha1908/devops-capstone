"""Application configuration loaded from environment variables."""

from dataclasses import dataclass
import os
import tempfile


def _default_db_path() -> str:
    return os.path.join(tempfile.gettempdir(), "orderflow.db")


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the OrderFlow microservice."""

    app_name: str = os.getenv("APP_NAME", "orderflow-api")
    app_version: str = os.getenv("APP_VERSION", "1.0.0")
    deployment_track: str = os.getenv("DEPLOYMENT_TRACK", "stable")
    environment: str = os.getenv("ENVIRONMENT", "development")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    db_path: str = os.getenv("ORDERFLOW_DB_PATH", _default_db_path())
    simulate_error_rate: float = float(os.getenv("SIMULATE_ERROR_RATE", "0.0"))


def get_settings() -> Settings:
    """Return a fresh Settings snapshot from current environment variables."""
    return Settings(
        app_name=os.getenv("APP_NAME", "orderflow-api"),
        app_version=os.getenv("APP_VERSION", "1.0.0"),
        deployment_track=os.getenv("DEPLOYMENT_TRACK", "stable"),
        environment=os.getenv("ENVIRONMENT", "development"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        db_path=os.getenv("ORDERFLOW_DB_PATH", _default_db_path()),
        simulate_error_rate=float(os.getenv("SIMULATE_ERROR_RATE", "0.0")),
    )
