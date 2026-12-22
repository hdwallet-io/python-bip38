#!/usr/bin/env python3

# Copyright © 2023-2026, Meheret Tesfaye Batu <meherett.batu@gmail.com>
# Distributed under the MIT software license, see the accompanying
# file COPYING or https://opensource.org/license/mit

import hashlib

from bip38.bip38 import BIP38
from bip38.cryptocurrencies import Triangles
from bip38.libs.base58 import check_decode
from bip38.wif import private_key_to_wif


# The Triangles key of python-hdwallet at m/44'/2223'/0'/0/0 of the "abandon ... about" mnemonic,
# its address checked with bip_utils (P2PKH prefix 65, WIF prefix 193 of triangles_v5 src/base58.h)
PRIVATE_KEY: str = "793818ceb675caf19085530cceeeb70e79d42e1d02139dc6ea003b3f6355d869"
WIF: str = "VcyL8QyEZ662TMq8TTDoHMkA9pKBUMUpjg7iteNVNVN8jSe5gCqs"
ADDRESS: str = "TWrw4PfBWQkanfBfEVrAhLkhjyJaMQLNE6"
ENCRYPTED_WIF: str = "6PYPvdwBB2mMPY3Lq6MYgr7AAREUVojL1VoLCSyYsFSJD7sX1ipetfJPxG"

EC_MULTIPLY: dict = {
    "intermediate_passphrase": "passphraseb7ruSMxpLXYjC4jcnMmVFrA1T4MhCU2NQJBuAafWDroywY1VE2mKS1LTUAQySa",
    "seed": "99241d58245c883896f80843d2846672d7312e6195ca1a6c",
    "private_key": "f8b13003012f554e859156356a947cbc856181aa14bba74c2b1e7200b3abd702",
    "encrypted_wif": "6PoSQi8rQLh9C7TRpczZ9eYycP9z1fWYpPWXKZ1WjbcEpP6Eh9yZ47SBDu",
    "confirmation_code": "cfrm38VXdGs96Ws1s6unsHx3MFmbCRxuZzNPhkgBYxUdMSGx9QQLzCAW5WZn5SnkiBn5fyrxhUg",
    "address": "TFkbDjVJRmpH4eWfmy2odf4FLWjAB4CdpU",
    "wif": "VhF7zv6e4883DdbGZFb5Uh23c8YXSqNewuPnB4NNb4VrL1Fr6gCs"
}


def address_hash(address: str) -> bytes:
    return hashlib.sha256(hashlib.sha256(address.encode()).digest()).digest()[:4]


def test_triangles_no_ec_multiply():

    bip38: BIP38 = BIP38(cryptocurrency=Triangles, network="mainnet")
    assert private_key_to_wif(PRIVATE_KEY, cryptocurrency=Triangles, network="mainnet", wif_type="wif-compressed") == WIF

    encrypted_wif: str = bip38.encrypt(wif=WIF, passphrase="TestingOneTwoThree")
    assert encrypted_wif == ENCRYPTED_WIF
    # The encrypted key commits to the Triangles address
    assert check_decode(encrypted_wif)[3:7] == address_hash(ADDRESS)

    decrypted: dict = bip38.decrypt(encrypted_wif=encrypted_wif, passphrase="TestingOneTwoThree", detail=True)
    assert decrypted["private_key"] == PRIVATE_KEY
    assert decrypted["wif"] == WIF
    assert decrypted["address"] == ADDRESS


def test_triangles_ec_multiply():

    bip38: BIP38 = BIP38(cryptocurrency=Triangles, network="mainnet")
    assert bip38.intermediate_code(
        passphrase="MOLON LABE", lot=100000, sequence=1, owner_salt="75ed1cdeb254cb38"
    ) == EC_MULTIPLY["intermediate_passphrase"]

    created: dict = bip38.create_new_encrypted_wif(
        intermediate_passphrase=EC_MULTIPLY["intermediate_passphrase"],
        wif_type="wif-compressed",
        seed=EC_MULTIPLY["seed"]
    )
    assert created["encrypted_wif"] == EC_MULTIPLY["encrypted_wif"]
    assert created["confirmation_code"] == EC_MULTIPLY["confirmation_code"]
    assert created["address"] == EC_MULTIPLY["address"]
    assert check_decode(created["encrypted_wif"])[3:7] == address_hash(EC_MULTIPLY["address"])

    confirmed: dict = bip38.confirm_code(
        passphrase="MOLON LABE", confirmation_code=created["confirmation_code"], detail=True
    )
    assert confirmed["address"] == EC_MULTIPLY["address"]

    decrypted: dict = bip38.decrypt(
        encrypted_wif=created["encrypted_wif"], passphrase="MOLON LABE", detail=True
    )
    assert decrypted["private_key"] == EC_MULTIPLY["private_key"]
    assert decrypted["wif"] == EC_MULTIPLY["wif"]
    assert decrypted["address"] == EC_MULTIPLY["address"]
