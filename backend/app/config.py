from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "ACIS-MVP"
    database_url: str = "sqlite:///./acis.db"
    redis_url: str = "redis://localhost:6379/0"
    acis_api_key: str = "dev-acis-key"
    blocklist_file: str = "./data/blocklist.txt"
    report_dir: str = "./reports/generated"

settings = Settings()
