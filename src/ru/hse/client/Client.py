from typing import Optional, Sequence, Union

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient

_REGISTER_RAISING_CODES = {
    OperationResponse.NULL_ARGUMENT,
    OperationResponse.ALREADY_INITIATED,
    OperationResponse.UNDEFINED_ERROR,
    OperationResponse.CONNECTION_ERROR,
}
_LOGIN_RAISING_CODES = {
    OperationResponse.NULL_ARGUMENT,
    OperationResponse.UNDEFINED_ERROR,
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.ALREADY_LOGGED,
    OperationResponse.NO_USER_INCORRECT_PASSWORD,
}
_LOGOUT_RAISING_CODES = {
    OperationResponse.UNDEFINED_ERROR,
    OperationResponse.NULL_ARGUMENT,
    OperationResponse.NOT_LOGGED,
    OperationResponse.INCORRECT_SESSION,
    OperationResponse.CONNECTION_ERROR,
}


def _raise_or_log(
    exceptions: Sequence[OperationException], raising_codes: set[int]
) -> None:
    for exc in exceptions:
        if exc.response.code in raising_codes:
            raise exc
        print(exc)


class Client:
    def __init__(
        self,
        auth_source: Union[str, IAuthorizationSource],
        data_source: Optional[IAccountDataSource],
    ) -> None:
        if isinstance(auth_source, str) and data_source is None:
            base_api_client = ApiClient(auth_source)
            self.account_manager = AccountManager(base_api_client, base_api_client)
            return
        if isinstance(auth_source, str) or data_source is None:
            raise TypeError(
                "Client expects either (url: str, None) or "
                "(IAuthorizationSource, IAccountDataSource)"
            )
        self.account_manager = AccountManager(auth_source, data_source)

    def get_account_manager(self) -> AccountManager:
        return self.account_manager

    def _exceptions_since(self, size: int) -> list[OperationException]:
        return list(self.account_manager.get_exceptions())[size:]

    def register(self, login: str, password: str) -> Optional[Account]:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.register(login, password)
        if account is None:
            _raise_or_log(self._exceptions_since(size), _REGISTER_RAISING_CODES)
        return account

    def login(self, login: str, password: str) -> Optional[Account]:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.login(login, password)
        if account is None:
            _raise_or_log(self._exceptions_since(size), _LOGIN_RAISING_CODES)
        return account

    def logout(self, account: Account) -> bool:
        size = len(self.account_manager.get_exceptions())
        result = self.account_manager.logout(account)
        if not result:
            _raise_or_log(self._exceptions_since(size), _LOGOUT_RAISING_CODES)
        return result

    @staticmethod
    def _unwrap(response: OperationResponse) -> float:
        if response.code == OperationResponse.SUCCEED:
            return response.body
        if response.code == OperationResponse.INCORRECT_RESPONSE:
            print(response)
            return float("nan")
        raise OperationException(response)

    @staticmethod
    def get_balance(account: Account) -> float:
        return Client._unwrap(account.get_balance())

    @staticmethod
    def withdraw(account: Account, amount: float) -> float:
        return Client._unwrap(account.withdraw(amount))

    @staticmethod
    def deposit(account: Account, amount: float) -> float:
        return Client._unwrap(account.deposit(amount))
