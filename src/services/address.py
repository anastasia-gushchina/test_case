import logging
from typing import Any

import simplejson
from src.models.exceptions import AlreadyExistError, NotFoundError
from src.models.address import AddressModel
from src.services.base import BaseService

logger = logging.getLogger()


class AddressService(BaseService):
    prefix: str = "address:"
    ttl: int = 60*60*24
    use_json: bool = True

    def create(self, schema: AddressModel) -> dict[str, Any]:
        logger.info('Creating new address')
        exist = True
        try:
            self.get(schema.phone)
        except NotFoundError:
            exist = False

        if exist:
            raise AlreadyExistError()
        result: dict[str, Any] = super().set(schema.phone, schema.address)
        logger.info(f"Address for phone: {schema.phone} was created.")
        return simplejson.loads(result)

    def update(self, schema: AddressModel) -> bool:
        logger.info(f'Updating address for phone: {schema.phone}.')
        self.get(schema.phone)
        result: dict[str, Any] = super().set(schema.phone, schema.address)

        return simplejson.loads(result)

    def get(self, phone: str) -> dict | None:
        logger.info(f'Get address for phone {phone}.')
        address: dict[str, Any] = super().get(phone)
        if address is None:
            raise NotFoundError()
        return address

    def delete(self, phone: str) -> bool:
        logger.info(f'Deleting address for phone {phone}')
        self.get(phone)
        return super().delete(phone)

    def get_list(self, max_count: int) -> list[AddressModel]:
        logger.info("Get list")
        res_list = super().get_list(max_count)
        return [AddressModel(phone=k, address=v) for k, v in res_list.items()]
