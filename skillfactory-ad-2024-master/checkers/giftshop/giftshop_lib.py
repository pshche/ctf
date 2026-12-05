import re
import enum
import pickle
import random
import requests
from dataclasses import dataclass
from checklib import *
from bs4 import BeautifulSoup
import socket
import time
from pwn import *

PORT = 7490

@dataclass
class Offer:
    title: str
    amount: int
    price: int
    @classmethod
    def random(cls):
        titlex = rnd_string(16)
        amountx = random.randint(1,1000)
        pricex = random.randint(10,100)

        return Offer(
        title = titlex,
        amount = amountx,
        price = pricex,
    )
@dataclass
class User:
    username: str
    password: str

    @classmethod
    def random(cls):
        username = rnd_username()
        password = rnd_password()

        return User(
            username=username,
            password=password,
        )

class CheckMachine:
    @property
    def url(self):
        return f"{self.c.host}:{self.port}"

    def __init__(self, checker: BaseChecker):
        self.c = checker
        self.port = PORT

    def register(
        self,
        s,
        username: str,
        password: str,
        status: Status.MUMBLE
    ):
        s.sendlineafter(b'>> \n',b'2')
        s.sendlineafter(b': \n',username.encode())
        s.sendlineafter(b': \n',password.encode())
        result = s.recvuntil(b'\n').decode('utf-8')
        self.c.assert_(result.find("Registered sucessfully")!=-1,f"Failed to register.",status)

    def login(
        self,
        s,
        username: str,
        password: str,
        status: Status.MUMBLE
    ):
        s.sendlineafter(b'>> \n',b'1')
        s.sendlineafter(b': \n',username.encode())
        s.sendlineafter(b': \n',password.encode())
        result = s.recvuntil(b'\n').decode('utf-8')
        self.c.assert_(result.find("Logged in sucessfully")!=-1 , "Failed to login", status)

    def logout(self, s: socket.socket):
        s.send(b'6\n')
        s.close()
    def add_offer(self,s,
        title: str,
        amount: int,
        price: int,
        status: Status.MUMBLE
        ):

        s.sendlineafter(b'>> \n',b'2')
        s.sendlineafter(b': \n',title.encode())
        s.sendlineafter(b': \n',str(amount).encode()+b'\n')
        s.sendlineafter(b': \n',str(price).encode()+b'\n')
        result = s.recvuntil(b'\n').decode('utf-8')
        self.c.assert_(result.find("Sucessfully added")!=-1 , "Failed to add offer", status)
    def delete_offer(self,
            s,
            status:Status.MUMBLE):
        s.sendlineafter(b'>> \n',b'3')
        result = s.recvuntil(b'\n').decode('utf-8')
        self.c.assert_(result.find("sucessfully deleted")!=-1 , "Failed to delete offer", status)

    def buy_item(self,s,
                 of_id:int,
                 status:Status.MUMBLE):
        s.sendlineafter(b'>> \n',b'4')
        s.sendlineafter(b'item\n',str(of_id).encode())
        result = s.recvuntil(b'\n').decode('utf-8')
        self.c.assert_(result.find("Sucessfully bought")!=-1 , "Failed to bought item", status)
    def read_items(self,s:socket.socket):
        s.sendlineafter(b'>> \n',b'5')
        result = s.recvuntil(b'[+]').decode('utf-8')
        return result
