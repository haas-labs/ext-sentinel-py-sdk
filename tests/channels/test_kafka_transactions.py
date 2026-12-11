import copy
import json
import pathlib
from types import SimpleNamespace

import pytest

from sentinel.channels.kafka.transactions import InboundTransactionsChannel, is_empty_block_placeholder
from sentinel.models.transaction import Transaction

RESOURCES = pathlib.Path(__file__).parent / "resources"

# Real record from the ADI tx topic: the trunk ingest publishes it for an empty block (transaction_count == 0)
EMPTY_BLOCK_PLACEHOLDER = json.loads((RESOURCES / "adi_empty_block_placeholder.json").read_text())
# Real regular transaction from the same topic
TRANSACTION = json.loads((RESOURCES / "adi_transaction.json").read_text())


def message(value, offset: int = 0) -> SimpleNamespace:
    return SimpleNamespace(value=value, offset=offset)


@pytest.fixture
def channel():
    channel = InboundTransactionsChannel(
        name="transactions",
        sentry_name="test_sentry",
        sentry_hash="test_hash",
        topics=["adi.mainnet.tx"],
        bootstrap_servers="localhost:9092",
    )
    channel.received = []

    async def on_transaction(transaction: Transaction) -> None:
        channel.received.append(transaction)

    channel.on_transaction = on_transaction
    return channel


def test_is_empty_block_placeholder():
    assert is_empty_block_placeholder(EMPTY_BLOCK_PLACEHOLDER)
    assert not is_empty_block_placeholder(TRANSACTION)
    assert not is_empty_block_placeholder(None)

    # empty hash in a non-empty block is not the trunk placeholder
    record = copy.deepcopy(EMPTY_BLOCK_PLACEHOLDER)
    record["block"]["transaction_count"] = 1
    assert not is_empty_block_placeholder(record)


@pytest.mark.asyncio
async def test_kafka_transactions_skip_empty_block_placeholder(channel):
    await channel.on_message(message(EMPTY_BLOCK_PLACEHOLDER, offset=46941))
    assert channel.received == [], "Empty block placeholder must not reach the sentry"


@pytest.mark.asyncio
async def test_kafka_transactions_normal_transaction(channel):
    await channel.on_message(message(TRANSACTION))
    assert len(channel.received) == 1
    assert isinstance(channel.received[0], Transaction)
    assert channel.received[0].hash == TRANSACTION["hash"]


@pytest.mark.asyncio
async def test_kafka_transactions_invalid_transaction_still_raises(channel):
    record = copy.deepcopy(TRANSACTION)
    record.pop("input")
    with pytest.raises(RuntimeError, match="input"):
        await channel.on_message(message(record))
    assert channel.received == []


# Fields the trunk declares optional. trunk3 0.18 / 0.20 omit them when empty; trunk3 0.21 always writes them, null when empty.
TRUNK_OPTIONAL_TX_FIELDS = [
    "to_address",
    "gas_price",
    "max_fee_per_gas",
    "max_priority_fee_per_gas",
    "transaction_type",
    "receipt_contract_address",
    "receipt_root",
    "receipt_status",
    "receipt_effective_gas_price",
]
TRUNK_OPTIONAL_BLOCK_FIELDS = ["nonce", "sha3_uncles", "total_difficulty", "base_fee_per_gas"]


def trunk_legacy_record() -> dict:
    """Record as trunk3 0.18 / 0.20 publish it when the optional fields are empty: the keys are missing"""
    record = copy.deepcopy(TRANSACTION)
    for field in TRUNK_OPTIONAL_TX_FIELDS:
        record.pop(field, None)
    for field in TRUNK_OPTIONAL_BLOCK_FIELDS:
        record["block"].pop(field, None)
    return record


def trunk_021_record() -> dict:
    """Record as trunk3 0.21 publishes it when the optional fields are empty: every key present, null, plus new keys"""
    record = copy.deepcopy(TRANSACTION)
    for field in TRUNK_OPTIONAL_TX_FIELDS:
        record[field] = None
    for field in TRUNK_OPTIONAL_BLOCK_FIELDS:
        record["block"][field] = None
    record["block"]["tx"] = None
    record["authorizationList"] = None
    record["accessList"] = [{"address": "0x320346b72da29a680c0314440d5a93255eb05414", "storage_keys": []}]
    record["sim"] = None
    return record


@pytest.mark.asyncio
async def test_kafka_transactions_trunk_legacy_record_without_optional_fields(channel):
    record = trunk_legacy_record()
    for field in ("receipt_contract_address", "max_fee_per_gas", "to_address"):
        assert field not in record

    await channel.on_message(message(record))

    assert len(channel.received) == 1
    tx = channel.received[0]
    assert tx.hash == TRANSACTION["hash"]
    assert tx.contract_address is None
    assert tx.max_fee_per_gas is None
    assert tx.to_address is None
    assert tx.gas_price is None
    assert tx.root is None
    assert tx.status is None
    assert tx.block.total_difficulty is None
    assert tx.block.nonce is None


@pytest.mark.asyncio
async def test_kafka_transactions_trunk_021_record_with_nulls_and_extra_fields(channel):
    await channel.on_message(message(trunk_021_record()))

    assert len(channel.received) == 1
    tx = channel.received[0]
    assert tx.hash == TRANSACTION["hash"]
    assert tx.contract_address is None
    assert tx.max_fee_per_gas is None
    assert tx.to_address is None
    assert tx.block.total_difficulty is None
    assert tx.block.sha3_uncles is None
    # keys the model does not know are ignored, not rejected
    assert not hasattr(tx, "accessList")
    assert not hasattr(tx.block, "tx")


@pytest.mark.asyncio
async def test_kafka_transactions_trunk_021_record_with_values(channel):
    record = copy.deepcopy(TRANSACTION)
    record["receipt_contract_address"] = "0x9f8f72aa9304c8b593d555f12ef6589cc3a579a2"
    record["block"]["total_difficulty"] = 58750003716598355984384
    record["block"]["tx"] = None
    record["authorizationList"] = None
    record["accessList"] = None
    record["sim"] = None

    await channel.on_message(message(record))

    tx = channel.received[0]
    assert tx.contract_address == "0x9f8f72aa9304c8b593d555f12ef6589cc3a579a2"
    assert tx.max_fee_per_gas == TRANSACTION["max_fee_per_gas"]
    assert tx.to_address == TRANSACTION["to_address"]
    assert tx.status == 1
    assert tx.block.total_difficulty == 58750003716598355984384
