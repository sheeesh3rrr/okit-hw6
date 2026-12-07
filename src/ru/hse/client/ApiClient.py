from typing import Any

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse

DEFAULT_TIMEOUT_SECONDS = 10


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str) -> None:
        self.connection_uri = url

    def _post_json(self, path: str, body: dict[str, Any]) -> OperationResponse:
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}{path}",
                json=body,
                headers=headers,
                timeout=DEFAULT_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as exc:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(exc))

    def withdraw(self, login: str, session: int, amount: float) -> OperationResponse:
        return self._post_json(
            "/account/withdraw",
            {"login": login, "session": session, "amount": amount},
        )

    def deposit(self, login: str, session: int, amount: float) -> OperationResponse:
        return self._post_json(
            "/account/deposit",
            {"login": login, "session": session, "amount": amount},
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post_json(
            "/account/balance",
            {"login": login, "session": session},
        )

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post_json("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post_json("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post_json(
            "/account/logout",
            {"login": login, "session": active_session},
        )
