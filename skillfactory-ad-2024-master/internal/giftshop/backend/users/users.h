#include <string>
#include <vector>
#include <iostream>
#include "../shop/items/items.h"

#ifndef USERS
#define USERS

class User{
    private:
    std::string name;
    std::vector<Item> items;
    unsigned int money = 1000;
    unsigned int id;
    public:
    User(std::string& name):name{name}{}
    User(){}
    ~User(){};
    std::string& get_name(){return name;}
    unsigned int get_id(){return id;}
    unsigned int get_money(){return money;}
    void set_money(unsigned int money){this->money = money;}
    void set_name(std::string& name){this->name = name;}
    void set_id(unsigned int id){this->id=id;}
    void add_item(Item& item);
    std::vector<Item>& get_items(){return items;}
    std::string get_items_info();
};

#endif //USERS
