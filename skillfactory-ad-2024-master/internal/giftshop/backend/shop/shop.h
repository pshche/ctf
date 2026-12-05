#include <iostream>
#include <string>
#include <unordered_map>
#include "./items/items.h"
#include "../users/users.h"
#ifndef SHOP
#define SHOP
typedef struct Offer{
    Item item;
    unsigned int price;
    unsigned int amount;
    Offer(std::string& title,Type type,unsigned int amount,unsigned int price):price{price},item{title,type},amount{amount}{};
    ~Offer(){};
}Offer;

class Shop{
    std::unordered_map<unsigned int,Offer>offers;
    public:
    Shop();
    void add_offer(unsigned int id,std::string& title,Type type,unsigned int amount,unsigned int price);
    void delete_offer(unsigned int id);
    void buy_item(unsigned int id,User& usr);
    std::string get_all_offer_information();
};

#endif //SHOP
