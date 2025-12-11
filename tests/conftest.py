from fastapi import Request
from fastapi.testclient import TestClient
from src.secutity import JwtAccessBearer
from main import app 
from src.secutity import access_security


class OverrideJWTBearer(JwtAccessBearer):
    async def __call__(self, request: Request):
        return True


app.dependency_overrides[access_security] = OverrideJWTBearer("secret")
client = TestClient(app)

