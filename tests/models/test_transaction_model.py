import json

import pytest

from sentinel.models.transaction import Block, Transaction


@pytest.mark.parametrize(
    "file_path",
    [
        "tests/models/resources/tx-block-fail.json",
        "tests/models/resources/tx-block-success.json",
    ],
)
def test_block_message_parsing(file_path):
    block_data = json.load(open(file_path))
    print(block_data)
    block = Block(**block_data)
    assert block.total_difficulty == 58750003716598355984384


@pytest.mark.parametrize(
    "file_path",
    [
        "tests/models/resources/tx-fail.json",
        "tests/models/resources/tx-success.json",
    ],
)
def test_transaction_message_parsing(file_path):
    tx_data = json.load(open(file_path))
    transaction = Transaction(**tx_data)
    assert transaction.block.total_difficulty == 58750003716598355984384


@pytest.mark.parametrize("total_difficulty", [None, "missing"])
def test_block_without_total_difficulty(total_difficulty):
    with open("tests/models/resources/tx-block-success.json") as f:
        block_data = json.load(f)
    if total_difficulty == "missing":
        block_data.pop("total_difficulty")
    else:
        block_data["total_difficulty"] = total_difficulty
    assert Block(**block_data).total_difficulty is None


def test_evm_chain_models_accept_trunk_nulls():
    from sentinel.models.chains.evm.transaction import EVMTransaction

    with open("tests/channels/resources/adi_transaction.json") as f:
        tx_data = json.load(f)
    for field in ("to_address", "gas_price", "max_fee_per_gas", "receipt_root", "receipt_status"):
        tx_data[field] = None
    tx_data["receipt_contract_address"] = None
    tx_data["block"]["total_difficulty"] = None
    tx_data["block"]["nonce"] = None
    tx_data["accessList"] = None
    transaction = EVMTransaction(**tx_data)
    assert transaction.block.total_difficulty is None
    assert transaction.contract_address is None
    assert transaction.status is None
