from ru.hse.Account import Account
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.Client import Client
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse


_ = OperationResponse.ACCOUNT_MANAGER_RESPONSE
_ = OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE
_ = OperationResponse.UNDEFINED_ERROR_RESPONSE
_ = OperationResponse.NOT_LOGGED_RESPONSE
_ = OperationResponse.INCORRECT_SESSION_RESPONSE
_ = OperationResponse.SUCCEED_RESPONSE
_ = OperationResponse.NO_MONEY_RESPONSE
_ = OperationResponse.ENCODING_ERROR_RESPONSE
_ = OperationResponse.ALREADY_INITIATED_RESPONSE
_ = OperationResponse.NULL_ARGUMENT_EXCEPTION
_ = OperationResponse.CONNECTION_ERROR_RESPONSE

_ = Account("x").get_login
_ = Account("x").get_active_session
_ = Account("x").init_data_storage
_ = AccountManager.get_encoded_password
_ = Client.__init__
_ = Client.get_account_manager
_ = Client.get_balance
_ = Client.withdraw
_ = Client.deposit
_ = OperationException(OperationResponse(0)).to_result_string
