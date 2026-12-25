"""Retired live-operation request contracts.

The private offline application uses core.research_contract.ResearchConfig.
These names are retained only to fail closed for legacy local imports.
"""


class _RetiredRequest:
    def __init__(self, *args, **kwargs):
        raise RuntimeError("Legacy financial and prediction requests are disabled")


GorkConfig = StakeDiceRoll = StakeLimboRoll = StakePlinkoRoll = StakeKenoRoll = _RetiredRequest
StakeTip = StakeWithdrawal = LoginRequest = SaveStrategyRequest = StartBotRequest = _RetiredRequest
DicePredictRequest = DragonPredictRequest = ManualBetRequest = SetWalletRequest = SetGeminiKeyRequest = _RetiredRequest
