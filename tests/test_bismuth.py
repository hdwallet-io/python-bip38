#!/usr/bin/env python3

# Copyright © 2023-2026, Meheret Tesfaye Batu <meherett.batu@gmail.com>
# Distributed under the MIT software license, see the accompanying
# file COPYING or https://opensource.org/license/mit

import hashlib

import pytest

from bip38.bip38 import BIP38
from bip38.cryptocurrencies import Bismuth
from bip38.libs.base58 import check_decode
from bip38.wif import private_key_to_wif


# Private key and ECDSA addresses from the official Bismuth polysign test vectors:
# https://github.com/bismuthfoundation/polysign/blob/master/tests/test_addresses.py
PRIVATE_KEY: str = "e5b42f3c3fe02e161d42ff4707a174a5715b2badc7d4d3aebbea9081bd9123d5"
ADDRESSES: dict = {
    "mainnet": "Bis1SAk19HCWpDAThwFiaP9xA6zWjzsga7Hog",
    "testnet": "tBisH4YbEridY7Xw2Dv5sP727VA7tV2j5fTk7"
}

NO_EC_MULTIPLY: dict = {
    "mainnet": {
        "wif": "L4vE1dNdgKY8bhnVkAd4abAynRfvLoM2f2wPkQsfRRhqpm2a8kCU",
        "encrypted_wif": "6PYXL2rNy4RErso257zvtxtGtT8irexToDHMqng7eoCNb9dqfFb5b4Mhbe"
    },
    "testnet": {
        "wif": "cVHDUYNV7PEPm9Fm8aSBwug3QeyL1FSij55rrqLAvYMr5W7treVD",
        "encrypted_wif": "6PYSQuZPfjJvRNEqkWC6UqVneXFzMubRUoFw9qxG7Bg5RAT5F43Gbivhpq"
    }
}

EC_MULTIPLY: dict = {
    "intermediate_passphrase": "passphraseb7ruSMxpLXYjC4jcnMmVFrA1T4MhCU2NQJBuAafWDroywY1VE2mKS1LTUAQySa",
    "seed": "99241d58245c883896f80843d2846672d7312e6195ca1a6c",
    "private_key": "f8b13003012f554e859156356a947cbc856181aa14bba74c2b1e7200b3abd702",
    "mainnet": {
        "encrypted_wif": "6PoGYWNKShFWQpNRyRpAJX9jg5TwQsKcT5t93BrNJSxFk6G9MskVhrAcip",
        "confirmation_code": "cfrm38VX58KJ4bqfZTxTSL1u3Vu8FEbJsZRk9Re5eEEJSeuoBKJSP24FpqAC6HwAD9fXs6SNtVC",
        "address": "Bis1KxWn5mT6ydwJ3dGx9rfdT6xhY3GdCoDgD",
        "wif": "L5Z8qRgAg8a6szjLcKw2jNsPRtV8BdkQNBuJoXrDfxWb2VFahLcC"
    },
    "testnet": {
        "encrypted_wif": "6PoN4sbWThjbEXptXg3iXSom4YfmwrUuAJmKLy2pjf3ZRQcsY8XDTNYkMN",
        "confirmation_code": "cfrm38VXP8F4p7ZXGvo6CwKt5Nm5YtVNT9jS5kj2ptTPu45kgGM2is6UR5QSGNHXj6TT32TbpXi",
        "address": "tBisArKNBLyDhYJmMuwKSrchQV8JgXRe3apSo",
        "wif": "cVv8JLg27CGN3SCbzjkA6hNT47nXr5r6SE3muxJjB5AbHEMpjGHE"
    }
}


def address_hash(address: str) -> bytes:
    return hashlib.sha256(hashlib.sha256(address.encode()).digest()).digest()[:4]


@pytest.mark.parametrize("network", ["mainnet", "testnet"])
def test_bismuth_no_ec_multiply(network):

    bip38: BIP38 = BIP38(cryptocurrency=Bismuth, network=network)
    wif: str = private_key_to_wif(PRIVATE_KEY, cryptocurrency=Bismuth, network=network, wif_type="wif-compressed")
    assert wif == NO_EC_MULTIPLY[network]["wif"]

    encrypted_wif: str = bip38.encrypt(wif=wif, passphrase="TestingOneTwoThree")
    assert encrypted_wif == NO_EC_MULTIPLY[network]["encrypted_wif"]
    # The encrypted key commits to the official Bismuth address
    assert check_decode(encrypted_wif)[3:7] == address_hash(ADDRESSES[network])

    decrypted: dict = bip38.decrypt(encrypted_wif=encrypted_wif, passphrase="TestingOneTwoThree", detail=True)
    assert decrypted["private_key"] == PRIVATE_KEY
    assert decrypted["wif"] == wif
    assert decrypted["address"] == ADDRESSES[network]


@pytest.mark.parametrize("network", ["mainnet", "testnet"])
def test_bismuth_ec_multiply(network):

    bip38: BIP38 = BIP38(cryptocurrency=Bismuth, network=network)
    assert bip38.intermediate_code(
        passphrase="MOLON LABE", lot=100000, sequence=1, owner_salt="75ed1cdeb254cb38"
    ) == EC_MULTIPLY["intermediate_passphrase"]

    created: dict = bip38.create_new_encrypted_wif(
        intermediate_passphrase=EC_MULTIPLY["intermediate_passphrase"],
        wif_type="wif-compressed",
        seed=EC_MULTIPLY["seed"]
    )
    assert created["encrypted_wif"] == EC_MULTIPLY[network]["encrypted_wif"]
    assert created["confirmation_code"] == EC_MULTIPLY[network]["confirmation_code"]
    assert created["address"] == EC_MULTIPLY[network]["address"]
    assert check_decode(created["encrypted_wif"])[3:7] == address_hash(EC_MULTIPLY[network]["address"])

    confirmed: dict = bip38.confirm_code(
        passphrase="MOLON LABE", confirmation_code=created["confirmation_code"], detail=True
    )
    assert confirmed["address"] == EC_MULTIPLY[network]["address"]

    decrypted: dict = bip38.decrypt(
        encrypted_wif=created["encrypted_wif"], passphrase="MOLON LABE", detail=True
    )
    assert decrypted["private_key"] == EC_MULTIPLY["private_key"]
    assert decrypted["wif"] == EC_MULTIPLY[network]["wif"]
    assert decrypted["address"] == EC_MULTIPLY[network]["address"]
