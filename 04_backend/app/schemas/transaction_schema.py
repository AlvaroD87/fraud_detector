import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class TransactionBase(BaseModel):
    transaction : dict[str, Any]

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)


class TransactionFraudDetailBase(BaseModel):
    user_id : str = Field(max_length=50)
    froud_score : float
    froud_reasons : list[str]

class TransactionFraudDetailCreate(TransactionFraudDetailBase):
    pass

class TransactionFraudDetailResponse(TransactionFraudDetailBase):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)


class TransactionEnrichedCreate(TransactionFraudDetailBase):
    transactions : list[dict[str, Any]]

class TransactionEnrichedResponse(TransactionFraudDetailResponse):
    transactions : list[TransactionResponse]

    model_config = ConfigDict(from_attributes=True)