#!/usr/bin/env python3

# Copyright © 2023-2026, Meheret Tesfaye Batu <meherett.batu@gmail.com>
# Distributed under the MIT software license, see the accompanying
# file COPYING or https://opensource.org/license/mit

import pytest

from bip38 import BIP38
from bip38.cryptocurrencies import (
    Dogecoin, Namecoin
)
from bip38.wif import (
    private_key_to_wif, wif_to_private_key
)

# The mainnet WIF prefixes of the node software: Dogecoin 158 (0x9e), Namecoin 180 (0xb4).
# The Dogecoin WIF is from Dogecoin Core's base58_keys_valid.json; the same vectors as python-hdwallet
PRIVATE_KEY: str = "81517fd848ebfeda7e2c684e7a3f5ebbb28b15d52d33d8a201d8873a0cdaf761"


@pytest.mark.parametrize("cryptocurrency, wif_prefix, wif, wif_compressed", [
    (
        Dogecoin, 0x9e,
        "6K7a8wZW8A1oZxNd7wZz8PhgAAaDxybkzNpD1sGVvmSaBmc3Hg2",
        "QSx1G3pTYanYYTQSRdrb9dCXqTFeE4pRAFHN2psQgK9sUACsL5f7"
    ),
    (
        Namecoin, 0xb4,
        "73sx23SCsWtnY1A94hDy7StiJg82GU92JSNaPAQDoBb73PjGa4z",
        "ThhsqbkFPxwZyqhLbJYEfTHFK1fzbGnQjxzELpVVUqjXfSXyHd7z"
    )
], ids=["Dogecoin", "Namecoin"])
def test_mainnet_wif_prefix(cryptocurrency, wif_prefix, wif, wif_compressed):

    assert cryptocurrency.NETWORKS["mainnet"]["wif_prefix"] == wif_prefix
    assert private_key_to_wif(PRIVATE_KEY, wif_type="wif", cryptocurrency=cryptocurrency) == wif
    assert private_key_to_wif(PRIVATE_KEY, wif_type="wif-compressed", cryptocurrency=cryptocurrency) == wif_compressed
    assert wif_to_private_key(wif, cryptocurrency=cryptocurrency) == PRIVATE_KEY

    bip38: BIP38 = BIP38(cryptocurrency=cryptocurrency, network="mainnet")
    encrypted_wif: str = bip38.encrypt(wif=wif_compressed, passphrase="hdwallet")
    assert bip38.decrypt(encrypted_wif=encrypted_wif, passphrase="hdwallet") == wif_compressed
