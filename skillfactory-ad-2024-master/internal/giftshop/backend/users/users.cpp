#include "users.h"
#include <string>

void User::add_item(Item& item){
    items.push_back(item);
}

std::string User::get_items_info(){
    std::string info;
    int number =1;
    for(auto i:items){
        info+="Item: ";
        info+=std::to_string(number)+"\n";
        info+="Title: \n";
        info+=i.get_title();
        number++;
    }
    return info;
}
