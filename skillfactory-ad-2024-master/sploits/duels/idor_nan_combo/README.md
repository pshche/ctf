# Combination of IDOR in /challenge/accept and inifinite power glitch

Пользователи с флагами по своему поведению делятся на три категории:

1. С маленьким показателем `defense`, не принимающие запросы на дуэль
2. С высоким показателем `defense`, принимающие запросы на дуэль
3. С высоким показателем `defense`, не принимающие запросы на дуэль

Комбинация уязвимостей [accept_challenge_idor](/sploits/duels/accept_challenge_idor/) и [infinite_power_glitch](/sploits/duels/infinite_power_glitch/) позволяет побеждать пользователей любой категории.

Скрипт, эксплуатирующий комбинацию этих уязвимостей, находится в [sploit.py](./sploit.py).

## Как исправить?

Необходимо исправить хотя бы одну из уязвимостей [accept_challenge_idor](/sploits/duels/accept_challenge_idor/) и [infinite_power_glitch](/sploits/duels/infinite_power_glitch/).
