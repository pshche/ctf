# Giftshop
## Уязвимости сервиса
### 1) Backdoor
В сервисе есть бэкдор.

```cpp

if(strcmp(new_off.item.title,"backdoor")==0){
        system("/bin/sh");
    }
```

При создании оффера с описанием "backdoor" атакующий получит доступ к шеллу, после чего сможет считывать флаги всех остальных пользователей.

Уязвимость исправляется удалением бэкдора

### 2) Возможность заново зарегистрировать пользователя, тем самым изменить пароль текущего 

(Нет проверки не зарегистрированность пользователя)
```cpp

void Autorization::register_user(std::string& name,std::string& password){

    std::ofstream out;
    std::filesystem::create_directory(path+"/"+name);
    out.open(path+"/"+name+"/pass.txt");
    out<<password;
    out.close();
    std::cout<<"Registered sucessfully";
};
```
В сервисе есть логическая ошибка, которая позволяет заново зарегистрировать пользователя, чем может изменить его пароль и считать его секретную информацию.

Уязвимость исправляется добавлением проверки зарегистрированности пользователя

### 3) stack overflow 
Можно переполнить стек и перетереть адрес возврата.
```cpp
typedef struct Item{
    Type type;
    char title[48]; //Overflow
    Item(std::string& title,Type type):type{type}{
        title.copy(this->title,title.size());
        this->title[title.size()]='\0';
    }
    ~Item(){};
    std::string get_title(){return std::string(title);}
    void set_title(std::string& title){title.copy(this->title,title.size(),0);}
}Item;};
```
При создании оффера мы можем передать в title строку неограниченного размера, которая потом будет скопирована в буффер на стеке фиксированного размера(48 байт). Таким образом мы можем переполнить буффер и перетереть адрес возврата на system("/bin/sh")


