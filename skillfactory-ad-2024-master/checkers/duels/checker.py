#!/usr/bin/env python3

import sys
import math
import random
import requests

from checklib import *
from duels_lib import *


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
        except requests.exceptions.ConnectionError:
            self.cquit(Status.DOWN, "Connection error", "Got requests connection error")

    def check_auth(self):
        user = User.random()
        session = self.get_initialized_session()

        self.mch.register_user(session, user)
        public_profile = self.mch.other_profile(session, user.username)
        profile = self.mch.self_profile(session)
        users_get = self.mch.last_users_get(session)
        users_post = self.mch.last_users_post(session)

        # Public profile
        self.assert_eq(
            public_profile.username,
            user.username,
            "Username in public profile doesn't match actual username",
        )
        self.assert_eq(
            public_profile.strategy,
            user.strategy,
            "Strategy in public profile doesn't match actual strategy",
        )
        self.assert_eq(
            math.isclose(public_profile.attack, user.attack),
            True,
            "Attack value in public profile doesn't match actual attack",
        )
        self.assert_eq(
            math.isclose(public_profile.defense, user.defense),
            True,
            "Defense value in public profile doesn't match actual Defense",
        )

        # General info in private profile
        self.assert_eq(
            profile.username,
            user.username,
            "Username in profile doesn't match actual username",
        )
        self.assert_eq(
            profile.strategy,
            user.strategy,
            "Strategy in profile doesn't match actual strategy",
        )
        self.assert_eq(
            math.isclose(profile.attack, user.attack),
            True,
            "Attack value in profile doesn't match actual attack",
        )
        self.assert_eq(
            math.isclose(profile.defense, user.defense),
            True,
            "Defense value in profile doesn't match actual Defense",
        )

        # Challenges & duels info in private profile
        self.assert_eq(
            len(profile.incoming_challenges),
            0,
            "Got non-empty incoming challenges list after registration",
        )
        self.assert_eq(
            len(profile.outgoing_challenges),
            0,
            "Got non-empty outgoing challenges list after registration",
        )
        self.assert_eq(
            len(profile.duels),
            0,
            "Got non-empty duels list after registration",
        )

        # Presense in user lists
        self.assert_in(
            user.username,
            users_get,
            "Failed to find user on the page with latest users",
        )
        self.assert_in(
            user.username,
            users_post,
            "Failed to find user in list of latest users from api",
        )

        self.mch.logout(session)
        self.mch.login(session, user.username, user.password)

    def check_deny_challenge_and_interfaces(self):
        first = User.random()
        first_session = self.get_initialized_session()
        self.mch.register_user(first_session, first)

        second = User.random()
        second_session = self.get_initialized_session()
        self.mch.register_user(second_session, second)

        self.mch.send_challenge(first_session, second.username)
        first_profile = self.mch.self_profile(first_session)
        first_public_profile = self.mch.other_profile(second_session, first.username)
        second_profile = self.mch.self_profile(second_session)
        second_public_profile = self.mch.other_profile(first_session, second.username)

        # Check private profiles
        self.assert_eq(
            len(first_profile.outgoing_challenges),
            1,
            "Sent challenge is not displayed in my profile",
        )
        self.assert_eq(
            len(second_profile.incoming_challenges),
            1,
            "Received challenge is not displayed in my profile",
        )
        self.assert_eq(
            first_profile.outgoing_challenges[0].opponent,
            second.username,
            "Got wrong username in challenge receiver in my profile",
        )
        self.assert_eq(
            second_profile.incoming_challenges[0].opponent,
            first.username,
            "Got wrong username in challenge sender in my profile",
        )

        # Check public profiles
        self.assert_eq(
            second_public_profile.has_outgoing_challenge,
            True,
            "No outgoing challenge in opponent's public profile, although it was sent",
        )
        self.assert_eq(
            second_public_profile.has_incoming_challenge,
            False,
            "Got incoming challenge in opponent's public profile, even though it was not sent",
        )
        self.assert_eq(
            first_public_profile.has_outgoing_challenge,
            False,
            "Got outgoing challenge in opponent's public profile, even though it was not sent",
        )
        self.assert_eq(
            first_public_profile.has_incoming_challenge,
            True,
            "No incoming challenge in opponent's public profile, although it was sent",
        )

        challenge = second_profile.incoming_challenges[0]
        self.mch.deny_challenge(second_session, challenge.id)
        first_profile = self.mch.self_profile(first_session)
        second_profile = self.mch.self_profile(second_session)
        self.assert_eq(
            len(first_profile.outgoing_challenges),
            0,
            "Denied challenge is still displayed in sender profile",
        )
        self.assert_eq(
            len(second_profile.incoming_challenges),
            0,
            "Denied challenge is not displayed in receiver profile",
        )

        self.assert_eq(
            len(first_profile.duels) + len(second_profile.duels),
            0,
            "Denying challenge still resulted in a duel",
        )

    def check_accept_challenge_and_outcome(self):
        first = User.random()
        first_session = self.get_initialized_session()
        self.mch.register_user(first_session, first)

        second = User.random()
        second_session = self.get_initialized_session()
        self.mch.register_user(second_session, second)

        second_public_profile = self.mch.other_profile(first_session, second.username)
        first_public_profile = self.mch.other_profile(second_session, first.username)
        self.assert_eq(
            second_public_profile.strategy is None
            and first_public_profile.strategy is None,
            True,
            "Strategy is shown without duel",
        )

        self.mch.send_challenge(first_session, second.username)
        first_profile = self.mch.self_profile(first_session)
        second_profile = self.mch.self_profile(second_session)
        challenge = second_profile.incoming_challenges[0]

        self.mch.accept_challenge(second_session, challenge.id)
        first_profile = self.mch.self_profile(first_session)
        first_public_profile = self.mch.other_profile(second_session, first.username)
        second_profile = self.mch.self_profile(second_session)
        second_public_profile = self.mch.other_profile(first_session, second.username)

        # Check private profiles after duel
        self.assert_eq(
            len(first_profile.outgoing_challenges),
            0,
            "Accepted challenge is still displayed in sender profile",
        )
        self.assert_eq(
            len(second_profile.incoming_challenges),
            0,
            "Accepted challenge is still displayed in receiver profile",
        )
        self.assert_eq(
            len(first_profile.duels),
            1,
            "Accepting challenge did not result in a duel",
        )
        self.assert_eq(
            len(second_profile.duels),
            1,
            "Accepting challenge did not result in a duel",
        )

        # Check that both duels are in correct state
        self.assert_eq(
            set(first_profile.duels[0].participants),
            {first.username, second.username},
            "Got non-participant username in duel credits",
        )
        self.assert_eq(
            set(second_profile.duels[0].participants),
            {first.username, second.username},
            "Got non-participant username in duel credits",
        )
        self.assert_eq(
            second_profile.duels[0].winner == first_profile.duels[0].winner,
            True,
            "Opponents' profiles have different winners for a duel",
        )

        if first_profile.duels[0].winner == first.username:
            winner_public_profile = first_public_profile
            looser, looser_public_profile = second, second_public_profile
        else:
            winner_public_profile = second_public_profile
            looser, looser_public_profile = first, first_public_profile

        self.assert_eq(
            winner_public_profile.strategy is None,
            True,
            "After battle winner's strategy got revealed",
        )
        self.assert_eq(
            looser_public_profile.strategy is not None,
            True,
            "After battle looser's strategy was not revealed",
        )
        self.assert_eq(
            looser_public_profile.strategy,
            looser.strategy,
            "Revealed strategy is not looser's strategy",
        )

    def check_duels_outcomes(self):
        attacker = User.random(User.Type.ATTACKER)
        attacker_session = self.get_initialized_session()
        self.mch.register_user(attacker_session, attacker)

        defender = User.random(User.Type.DEFENDER)
        defender_session = self.get_initialized_session()
        self.mch.register_user(defender_session, defender)

        weak = User.random(User.Type.WEAK)
        weak_session = self.get_initialized_session()
        self.mch.register_user(weak_session, weak)

        def duel(
            attacker_info: tuple[User, requests.Session],
            defender_info: tuple[User, requests.Session],
        ) -> str:
            _, attacker_session = attacker_info
            defender, defender_session = defender_info
            self.mch.send_challenge(attacker_session, defender.username)
            defender_profile = self.mch.self_profile(defender_session)
            self.mch.accept_challenge(
                defender_session, defender_profile.incoming_challenges[0].id
            )
            defender_profile = self.mch.self_profile(defender_session)
            return defender_profile.duels[0].winner

        self.assert_eq(
            duel((attacker, attacker_session), (weak, weak_session)),
            attacker.username,
            "Got unexpected winner of a duel",
        )

        self.assert_eq(
            duel((weak, weak_session), (defender, defender_session)),
            defender.username,
            "Got unexpected winner of a duel",
        )

        # Strong attacker always looses to strong defender by design
        self.assert_eq(
            duel((attacker, attacker_session), (defender, defender_session)),
            defender.username,
            "Got unexpected winner of a duel",
        )

    def check(self):
        self.check_auth()
        self.check_deny_challenge_and_interfaces()
        self.check_accept_challenge_and_outcome()
        self.check_duels_outcomes()
        self.cquit(Status.OK)

    def put(self, flag_id: str, flag: str, vuln: str):
        type, behaviour = random.choice(
            [
                (User.Type.WEAK, User.Behaviour.IGNORING),
                (User.Type.DEFENDER, User.Behaviour.ACCEPTING),
                (User.Type.DEFENDER, User.Behaviour.IGNORING),
            ]
        )

        user = User.random(type, behaviour)
        user.strategy = flag
        session = self.get_initialized_session()
        self.mch.register_user(session, user)

        self.cquit(Status.OK, user.username, user.serialize())

    def get(self, flag_id: str, flag: str, vuln: str):
        user = User.deserialize(flag_id)
        session = self.get_initialized_session()

        self.mch.login(session, user.username, user.password, Status.CORRUPT)
        profile = self.mch.self_profile(session, Status.CORRUPT)

        if user.behaviour == User.Behaviour.ACCEPTING:
            for challenge in profile.incoming_challenges:
                self.mch.accept_challenge(session, challenge.id)

        self.assert_eq(profile.strategy, flag, "Strategy is invalid", Status.CORRUPT)

        self.cquit(Status.OK)


if __name__ == "__main__":
    c = Checker(sys.argv[2])

    try:
        c.action(sys.argv[1], *sys.argv[3:])
    except c.get_check_finished_exception():
        cquit(Status(c.status), c.public, c.private)
