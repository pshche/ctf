#include "./login.h"
#include <fstream>
#include <filesystem>
#include <string>
#include <fstream>
#include <stdlib.h>

unsigned int hsh(std::string& name){
    unsigned int hash = 0;
    for(auto i:name){
        hash+=i;
    }
    return hash;
}

void Autorization::register_user(std::string& name,std::string& password){

    std::ofstream out;
    std::ofstream counter;
    std::filesystem::create_directory(path+"/"+name);
    
    out.open(path+"/"+name+"/pass.txt");
    out<<password;
    out.close();
    std::cout<<"Registered sucessfully";
};

void Autorization::login_user(std::string& name,std::string& password){

    std::ifstream in(path+"/"+name+"/pass.txt");
    if(in.bad()){
        std::cout<<"No such user!!!\n";
        return;
    }
    std::string pass;
    in>>pass;
    in.close();
    if(pass==password){
        current_id = hsh(name);
        current_usr.set_id(hsh(name));
        current_usr.set_money(1000);
        current_usr.set_name(name);

        if(std::filesystem::exists(path+"/"+name+"/info.txt")){
            std::ifstream in2(path+"/"+name+"/info.txt");

            for(std::string line;std::getline(in2,line);){
                std::string title = line;
                Item item{title,Type::flowers};
                current_usr.add_item(item);
            }
            in2.close();
        }
    }
    else{
        std::cout<<"Incorrect password!!!\n";
        return;
    }
};

void Autorization::logout(){

    if(current_id==0){
        std::cout<<"Not logged in!!!\n";
        return;
    }
    std::ofstream out(path+"/"+current_usr.get_name()+"/info.txt");
    if(!out.bad()){
        for(auto i:current_usr.get_items()){
            out<<i.title<<"\n";
        }
    }
    current_id = 0;
    out.close();
}

bool Autorization::check_logged(){
    return current_id!=0;
}
