from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict()

    environment: str = "dev"
    redis_url: str = ""
    authjwt_secret_key: str = 'fuEUxqQ+uobQxfdFd555VKcahysfzyl02EXmZaGUTH0jqs8RgxJIPHpRDIY='
    api_users: dict = {"test_admin":
                       {"password_hash":"3627909a29c31381a071ec27f7c9ca97726182aed29a7ddd2e54353322cfb30abb9e3a6df2ac2c20fe23436311d678564d0c8d305930575f60e2d3d048184d79", # noqa E501
                        "role": "admin"
                        }}

    redis_prefix: str = "base:"
    redis_default_ttl: int = 300
    redis_max_connections: int = 32


settings: Settings = Settings()
