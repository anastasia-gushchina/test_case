import logging
from typing import Annotated
from fastapi import APIRouter, Depends, Response, Security

from src.models.exceptions import AlreadyExistError, NotFoundError
from src.models.address import AddressModel, fix_phone
from src.secutity import access_security
from src.services.address import AddressService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/address", tags=["Кеширование адресов"], dependencies=[Security(access_security)])


@router.post("", summary="Создать адрес", status_code=201)
async def start_task(response: Response, address_data: AddressModel):
    try:
        res = AddressService().create(address_data)
    except AlreadyExistError:
        '''В эндпоинте только создаем, без обновления,
        чтобы случайно не изменить адрес для уже существующего номера телефона'''
        response.status_code = 409
        return {"message": "Phone number already exist"}
    return res


@router.put("", summary="Обновить адрес")
async def get_result(response: Response, address_data: AddressModel):
    try:
        res = AddressService().update(address_data)
    except NotFoundError:
        response.status_code = 404
        return {"message": "Phone number does not exist"}
    return res


@router.get("/{phone}", summary="Получить адрес")
async def task_queues(response: Response, phone: Annotated[str, Depends(fix_phone)]):
    res = {}
    try:
        res = AddressService().get(phone)
    except NotFoundError:
        response.status_code = 404
        return {"message": "Phone number does not exist"}
    return res


@router.delete("/{phone}", summary="Удалить данные адреса", status_code=204)
async def task_results(response: Response, phone: Annotated[str, Depends(fix_phone)]):
    try:
        AddressService().delete(phone)
    except NotFoundError:
        response.status_code = 404
        return {"message": "Phone number does not exist"}
    return "OK"


@router.get("/list/{max_count}", summary="Получить список адресов")
async def get_list(max_count: int):
    return AddressService().get_list(max_count)
