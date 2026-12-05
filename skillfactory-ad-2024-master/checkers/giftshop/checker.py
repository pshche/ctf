#!/usr/bin/env python3

import sys
import os
import math
import json
import random
import requests
import socket


argv = [c for c in sys.argv]
os.environ['PWNLIB_NOTERM'] = '1'

from checklib import *
from giftshop_lib import *
from pwn import *


context.log_level = 'critical'


def hsh(strx:str):
    hshx = 0
    for i in strx:
        hshx+=ord(i)
    return hshx

class Checker(BaseChecker):
    vulns: int = 1
    timeout: int = 15
    uses_attack_data: bool = True

    def __init__(self, *args, **kwargs):
        super(Checker, self).__init__(*args, **kwargs)
        self.mch = CheckMachine(self)

    def action(self, action, *args, **kwargs):
        try:
            super(Checker, self).action(action, *args, **kwargs)
        except ConnectionRefusedError:
            self.cquit(Status.DOWN, "Connection error", "Got requests connection error")

    def get_initialized_session(self) -> socket.socket:
        #s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s = remote(self.host,self.mch.port)
        #s.connect((self.host, self.mch.port))
        #s.settimeout(10)
        return s

    def check_shop(self,user:User):
        offer = Offer.random()
        session = self.get_initialized_session()
        self.mch.login(session,user.username,user.password,Status.MUMBLE)
        self.mch.add_offer(session,offer.title,offer.amount,offer.price,Status.MUMBLE)
        self.mch.buy_item(session,hsh(user.username),Status.MUMBLE)
        self.mch.delete_offer(session,Status.MUMBLE)
        self.mch.logout(session)

    def check_auth(self,user:User):
        session = self.get_initialized_session()
        self.mch.register(session,user.username,user.password,Status.MUMBLE)
        self.mch.login(session,user.username,user.password,Status.MUMBLE)
        self.mch.logout(session)

    def check(self):
        user = User.random()
        self.check_auth(user)
        self.check_shop(user)
        self.cquit(Status.OK)

    def put(self, flag_id: str, flag: str, vuln: str):
        session = self.get_initialized_session()
        user = User.random()
        offer = Offer.random()
        self.mch.register(session,user.username,user.password,Status.MUMBLE)
        self.mch.login(session,user.username,user.password,Status.MUMBLE)
        self.mch.add_offer(session,flag,offer.amount,offer.price,Status.MUMBLE)
        self.mch.buy_item(session,hsh(user.username),Status.MUMBLE)
        self.mch.delete_offer(session,Status.MUMBLE)
        self.mch.logout(session)
        userx = {"name":user.username,"password":user.password,}
        json_string = json.dumps(userx)
        self.cquit(Status.OK, user.username,json_string)

    def get(self, flag_id: str, flag: str, vuln: str):
        user = json.loads(flag_id)
        session = self.get_initialized_session()
        password = user.get('password')
        username = user.get('name')
        self.mch.login(session,username,password,Status.CORRUPT)
        items = self.mch.read_items(session)
        self.assert_(items.find(flag)!=-1,"Title is invalid",Status.CORRUPT)
        self.cquit(Status.OK)


if __name__ == "__main__":
    c = Checker(argv[2])

    try:
        c.action(argv[1], *argv[3:])
    except c.get_check_finished_exception():
        cquit(Status(c.status), c.public, c.private)
