import random
from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class _PreconditionFailed(Exception):

    def __init__(self, response: OperationResponse) -> None:
        super().__init__(str(response.code))
        self.response = response


class Account:
    _PRIVATE_KEY_SIZE = 256
    _REMAPPED_CODES = {
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.INCORRECT_SESSION,
        OperationResponse.NOT_LOGGED,
    }

    def __init__(self, login: str) -> None:
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self._private_key: list[str] = []
        self.active_session: Optional[int] = None

        r = random.Random(hash(login))  # nosec B311
        for _ in range(self._PRIVATE_KEY_SIZE):
            self._private_key.append(f"{r.getrandbits(64)} {r.random()}")

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def _handle_remote_response(
        self, response: OperationResponse, success_code: int
    ) -> OperationResponse:
        if response.code in self._REMAPPED_CODES:
            return OperationResponse(response.code)
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code == success_code and isinstance(response.body, float):
            return OperationResponse(success_code, response.body)
        if response.code == OperationResponse.NO_MONEY and isinstance(
            response.body, float
        ):
            return OperationResponse(OperationResponse.NO_MONEY, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def _ensure_ready(self) -> tuple[IAccountDataSource, int]:
        if self.storage is None:
            raise _PreconditionFailed(
                OperationResponse(OperationResponse.CONNECTION_ERROR)
            )
        if self.active_session is None:
            raise _PreconditionFailed(OperationResponse(OperationResponse.NOT_LOGGED))
        return self.storage, self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        try:
            storage, session = self._ensure_ready()
        except _PreconditionFailed as pre:
            return pre.response
        response = storage.withdraw(self.login, session, amount)
        return self._handle_remote_response(response, OperationResponse.SUCCEED)

    def deposit(self, amount: float) -> OperationResponse:
        try:
            storage, session = self._ensure_ready()
        except _PreconditionFailed as pre:
            return pre.response
        response = storage.deposit(self.login, session, amount)
        return self._handle_remote_response(response, OperationResponse.SUCCEED)

    def get_balance(self) -> OperationResponse:
        try:
            storage, session = self._ensure_ready()
        except _PreconditionFailed as pre:
            return pre.response
        response = storage.get_balance(self.login, session)
        return self._handle_remote_response(response, OperationResponse.SUCCEED)

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
