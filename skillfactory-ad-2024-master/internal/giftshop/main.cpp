#include "./backend/shop/shop.h"
#include "./backend/users/users.h"
#include "./backend/autorization/login.h"
#include <iostream>

int getnum(){
    int num=0;
    while(true){
        std::cin>>num;
        if(std::cin.good())
            break;
        else if(std::cin.eof())
            throw std::runtime_error("EOF reached");
        else{
            std::cin.clear();
            std::cin.ignore();
        }
    }
    return num;
}

std::string get_string(){
    std::string str;
    while(true){
        std::cin>>str;
        if(std::cin.good())
            break;
        else if(std::cin.eof())
            throw std::runtime_error("EOF reached");
        else{
            std::cin.clear();
            std::cin.ignore();
        }
    }
    return str;
}

void print_login(){
    std::cout<<"[+] Choose option:"<<"\n";
    std::cout<<"[+] 1.Login"<<"\n";
    std::cout<<"[+] 2.Register"<<"\n";
    std::cout<<">> "<<"\n";
}

void print_menu(){
    std::cout<<"[+] Choose option:"<<"\n";
    std::cout<<"[+] 1.Print offers"<<"\n";
    std::cout<<"[+] 2.Add offer"<<"\n";
    std::cout<<"[+] 3.Delete offer"<<"\n";
    std::cout<<"[+] 4.Buy item"<<"\n";
    std::cout<<"[+] 5.View user items"<<"\n";
    std::cout<<"[+] 6.Logout"<<"\n";
    std::cout<<">> "<<"\n";
 
}

int main(){
    Autorization log("./storage");
    Shop shop;
    while(true){
        print_login();
        int option = getnum();
        switch(option){
            case 1:
            {
            std::cout<<"Enter name: "<<"\n";
            std::string name = get_string();
            std::cout<<"Enter password: "<<"\n";
            std::string pass = get_string();
            log.login_user(name,pass);
            if(log.check_logged())
                std::cout<<"[+] Logged in sucessfully"<<"\n";
            }
            break;
            case 2:
            {
            std::cout<<"Enter name: "<<"\n";
            std::string name = get_string();
            std::cout<<"Enter password: "<<"\n";
            std::string pass = get_string();
            log.register_user(name, pass);
            break;
            }
            default:
            std::cout<<"Unknown option!!!"<<"\n";
            break;
        }
        //logged in
        while(log.check_logged()){
            print_menu();
            int option = getnum();
            switch(option){
                case 1:
                {   
                    std::string info = shop.get_all_offer_information();
                    std::cout<<"Offers: "<<"\n";
                    std::cout<<info;
                }
                break;
                case 2:
                {
                    std::cout<<"Enter offer title: "<<"\n";
                    std::string title = get_string();
                    std::cout<<"Enter amount: "<<"\n";
                    int amount = getnum();
                    std::cout<<"Enter price: "<<"\n";
                    int price = getnum();
                    shop.add_offer(log.get_current_id(),title, Type::flowers,amount,price);
                }
                break;
                case 3:
                shop.delete_offer(log.get_current_id());
                std::cout<<"Offer sucessfully deleted!!!"<<"\n";
                break;
                case 4:
                {
                std::cout<<"Enter offer id to buy item"<<"\n";
                int id = getnum();
                shop.buy_item(id,log.get_current_user());
                //std::cout<<"Sucessfully bought!!!"<<"\n";
                }
                break;
                case 5:
                {
                User current = log.get_current_user();
                std::string info = current.get_items_info();
                std::cout<<"Current user items: "<<"\n";
                std::cout<<info<<"\n";
                }
                break;
                case 6:
                log.logout();
                return 0;
                default:
                std::cout<<"Unknown option!!!"<<"\n";
                break;
            }
        }
    }

}

