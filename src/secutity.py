from datetime import timedelta

from fastapi_jwt import JwtAccessBearer


from src.settings import settings

access_security = JwtAccessBearer(secret_key=settings.authjwt_secret_key, access_expires_delta=timedelta(hours=3))
