import logging
from typing import Literal
from pydantic import BaseModel

from fastapi import FastAPI, HTTPException, Response, Security, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.openapi.utils import get_openapi
from fastapi.middleware.cors import CORSMiddleware
from fastapi_jwt import JwtAuthorizationCredentials

from src.models.exceptions import NotAuthenticatedException
from src.handlers.rest.address import router as address_router
from src.secutity import access_security

from src.settings import settings

logging.basicConfig(level=logging.DEBUG)


VERSION = "0.1"
PREFIX: str = "/api/v1"

logger = logging.getLogger("address_service")


app_cfg = {"version": VERSION}
app = FastAPI(title="Сервис сохранения адресов", **app_cfg)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    openapi_schema["components"]

    sec_schemes = openapi_schema["components"].get("securitySchemes", {})
    sec_schemes["bearerAuth"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }
    openapi_schema["components"]["securitySchemes"] = sec_schemes
    security = openapi_schema.get("security", [])
    security.append({"bearerAuth": []})
    openapi_schema["security"] = security
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

OkAnswer = Literal["OK"]

app.include_router(address_router)


@app.get("/liveness", include_in_schema=False)
async def liveness() -> OkAnswer:
    return "OK"


@app.exception_handler(NotAuthenticatedException)
def auth_exception_handler(request: Request, exc: NotAuthenticatedException):
    if request.url.path.startswith("/api/"):
        return JSONResponse({"status": "not_authorized"}, status_code=403)
    return RedirectResponse(url=app.url_path_for("login"))


class LoginSchema(BaseModel):
    login: str
    password: str


@app.post("/login", summary='Получение токена', tags=['Auth'])
async def auth_cooke(schema: LoginSchema, response: Response):
    import hashlib
    pass_hash: str = hashlib.sha512(schema.password.encode()).hexdigest()
    user_data: dict | None = settings.api_users.get(schema.login)
    if not user_data:
        raise HTTPException(status_code=401, detail="Bad login or password")
    elif user_data.get("password_hash") != pass_hash:
        logger.error(f"Pass: {pass_hash}")
        raise HTTPException(status_code=401, detail="Bad login or password")

    access_token = access_security.create_access_token(subject={"name": schema.login,
                                                                "role": user_data.get("role")})
    access_security.set_access_cookie(response, access_token)
    return {"access_token": access_token}


@app.get("/users/me", summary='Получение данных о зарегистрированном пользователе', tags=['Auth'])
def current_user(
    credentials: JwtAuthorizationCredentials = Security(access_security),
):
    return credentials.subject
