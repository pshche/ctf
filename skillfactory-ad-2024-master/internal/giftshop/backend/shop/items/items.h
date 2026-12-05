#include <vector>
#include <string>
#include <cstring>
#include <iostream>
#ifndef ITEMS
#define ITEMS
enum Type{
    flowers,
    chocolate
};
typedef struct Item{
    Type type;
    char title[48]; //secret
    Item(std::string& title,Type type):type{type}{
        title.copy(this->title,title.size());
        this->title[title.size()]='\0';
    }
    ~Item(){};
    std::string get_title(){return std::string(title);}
    void set_title(std::string& title){title.copy(this->title,title.size(),0);}
}Item;

#endif //ITEMS 

