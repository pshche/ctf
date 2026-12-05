import re
import enum
import pickle
import random
import requests
from dataclasses import dataclass
from checklib import *
from bs4 import BeautifulSoup


PORT = 3000


@dataclass
class OutgoingChallenge:
    opponent: str


@dataclass
class IncomingChallenge:
    id: str
    opponent: str


@dataclass
class Duel:
    participants: tuple[str, str]
    winner: str

    @classmethod
    def with_winner(cls, first: str, second: str, first_won: bool):
        return Duel(participants=(first, second), winner=first if first_won else second)


@dataclass
class User:
    class Type(enum.Enum):
        RANDOM = enum.auto()
        WEAK = enum.auto()
        DEFENDER = enum.auto()
        ATTACKER = enum.auto()

    class Behaviour(enum.Enum):
        IGNORING = enum.auto()
        ACCEPTING = enum.auto()

    username: str
    password: str
    strategy: str
    attack: float
    defense: float
    behaviour: Behaviour | None

    @staticmethod
    def rnd_strategy():
        return " ".join(
            rnd_string(random.randint(3, 8)) for _ in range(random.randint(3, 8))
        )

    @staticmethod
    def clamp(f: float, min_value: float, max_value: float):
        return min(max(f, min_value), max_value)

    @classmethod
    def random(cls, type: Type = Type.RANDOM, behaviour: Behaviour | None = None):
        username = rnd_username()
        password = rnd_password()
        strategy = User.rnd_strategy()
        attack, defense = 0.0, 0.0

        if type == User.Type.RANDOM:
            attack = random.random() * 100
            defense = User.clamp(random.random() * 200, 0, max(0, 199 - 2 * attack))
        elif type == User.Type.ATTACKER:
            attack = random.random() * 20 + 80
            defense = User.clamp(random.random() * 200, 0, max(0, 199 - 2 * attack))
        elif type == User.Type.DEFENDER:
            defense = random.random() * 40 + 160
            attack = User.clamp(random.random() * 100, 0, max(0, 99 - defense / 2))
        elif type == User.Type.WEAK:
            attack = random.random() * 20
            defense = User.clamp(random.random() * 40, 0, max(0, 39 - 2 * attack))

        return User(
            username=username,
            password=password,
            strategy=strategy,
            attack=attack,
            defense=defense,
            behaviour=behaviour,
        )

    def serialize(self) -> str:
        bts = pickle.dumps(self)
        return bts.hex()

    @classmethod
    def deserialize(cls, raw: str) -> "User":
        return pickle.loads(bytes.fromhex(raw))


@dataclass
class MyProfile:
    username: str
    strategy: str
    attack: float
    defense: float
    incoming_challenges: list[IncomingChallenge]
    outgoing_challenges: list[OutgoingChallenge]
    duels: list[Duel]


@dataclass
class OtherProfile:
    username: str
    strategy: str | None
    attack: float
    defense: float
    has_incoming_challenge: bool
    has_outgoing_challenge: bool


def brew_soup(c: BaseChecker, text: str) -> BeautifulSoup:
    try:
        return BeautifulSoup(text, "html.parser")
    except Exception as e:
        c.cquit(Status.MUMBLE, "Failed to parse response", str(e))


class CheckMachine:
    @property
    def url(self):
        return f"http://{self.c.host}:{self.port}"

    def __init__(self, checker: BaseChecker):
        self.c = checker
        self.port = PORT

    def register(
        self,
        s: requests.Session,
        username: str,
        password: str,
        strategy: str = "",
        attack: float = 0,
        defense: float = 0,
    ):
        resp = s.post(
            f"{self.url}/auth/register",
            data={
                "username": username,
                "password": password,
                "strategy": strategy,
                "attack": attack,
                "defense": defense,
            },
        )
        self.c.assert_in("session", s.cookies, f"Failed to register: {resp.text}")

    def register_user(self, s: requests.Session, user: User):
        self.register(
            s, user.username, user.password, user.strategy, user.attack, user.defense
        )

    def login(
        self,
        s: requests.Session,
        username: str,
        password: str,
        status: Status = Status.MUMBLE,
    ):
        s.post(
            f"{self.url}/auth/login",
            data={
                "username": username,
                "password": password,
            },
        )
        self.c.assert_in("session", s.cookies, "Failed to login", status)

    def logout(self, s: requests.Session):
        s.post(f"{self.url}/auth/logout")
        self.c.assert_nin("session", s.cookies, "Failed to logout")

    def last_users_get(self, s: requests.Session) -> list[str]:
        resp = s.get(f"{self.url}/users")
        users = [
            match
            for match in re.findall(
                r'href="/profile\?username=(?P<username>[a-zA-Z0-9\-_]+)"', resp.text
            )
        ]
        return users

    def last_users_post(
        self,
        s: requests.Session,
        limit: int = 100,
        offset: int = 0,
    ) -> list[str]:
        resp = s.post(
            f"{self.url}/users",
            data={
                "limit": limit,
                "offset": offset,
            },
        )
        return [user["username"] for user in resp.json()]

    def self_profile(
        self,
        s: requests.Session,
        status: Status = Status.MUMBLE,
    ) -> MyProfile:
        raw_html = s.get(f"{self.url}").text

        soup = brew_soup(self.c, raw_html)
        try:
            general_div = soup.find("div", class_="grid")
            spans = general_div.find_all("span")
            username, strategy, attack, defense = map(lambda t: t.string, spans[1::2])
            attack = float(attack)
            defense = float(defense)
        except Exception as e:
            self.c.cquit(status, "Failed to parse general information", str(e))

        try:
            incoming_challenges = []
            for challenge in soup.find_all(
                string=re.compile("challenged you to a duel. You can")
            ):
                incoming_challenges.append(
                    IncomingChallenge(
                        id=re.search(
                            r"#accept-(?P<id>[a-zA-Z0-9\-_\.:\[\]\+\=]+)",
                            challenge.next["onclick"],
                        ).group("id"),
                        opponent=challenge.previous.string,
                    )
                )

            outgoing_challenges = []
            for challenge in soup.find_all(string=re.compile("You challenged")):
                outgoing_challenges.append(
                    OutgoingChallenge(
                        opponent=challenge.next.string,
                    )
                )

            duels = []
            for duel in soup.find_all(string=re.compile(r"You won against")):
                opponent = duel.next.string
                duels.append(Duel.with_winner(username, opponent, first_won=True))

            for duel in soup.find_all(string=re.compile(r"You lost to")):
                opponent = duel.next.string
                duels.append(Duel.with_winner(username, opponent, first_won=False))

        except Exception as e:
            self.c.cquit(
                status,
                "Failed to parse information about duels and challenges",
                str(e),
            )

        return MyProfile(
            username=username,
            strategy=strategy,
            attack=attack,
            defense=defense,
            incoming_challenges=incoming_challenges,
            outgoing_challenges=outgoing_challenges,
            duels=duels,
        )

    def other_profile(self, s: requests.Session, username: str) -> OtherProfile:
        raw_html = s.get(f"{self.url}/profile", params={"username": username}).text

        soup = brew_soup(self.c, raw_html)
        try:
            general_div = soup.find("div", class_="grid")
            spans = general_div.find_all("span")
            values = spans[1::2]
            if len(values) == 4:
                username, strategy, attack, defense = map(lambda t: t.string, values)
            else:
                username, attack, defense = map(lambda t: t.string, values)
                strategy = None
            attack = float(attack)
            defense = float(defense)
        except Exception as e:
            self.c.cquit(Status.MUMBLE, "Failed to parse general information", str(e))

        return OtherProfile(
            username=username,
            strategy=strategy,
            attack=attack,
            defense=defense,
            has_incoming_challenge="This user challenged you to a duel" in raw_html,
            has_outgoing_challenge="You challenged this user to a duel" in raw_html,
        )

    def send_challenge(self, s: requests.Session, opponent: str):
        s.post(f"{self.url}/challenge/send", params={"username": opponent})

    def deny_challenge(self, s: requests.Session, challenge_id: str):
        s.post(f"{self.url}/challenge/deny", params={"challengeId": challenge_id})

    def accept_challenge(self, s: requests.Session, challenge_id: str):
        s.post(f"{self.url}/challenge/accept", params={"challengeId": challenge_id})
