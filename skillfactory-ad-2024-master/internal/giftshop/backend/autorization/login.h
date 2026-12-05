#include <iostream>
#include <filesystem>
#include <queue>
#include "../users/users.h"
#define MAX 10
#ifndef LOGIN
#define LOGIN

class Autorization{
    std::string path;
    unsigned int current_id=0;
    User current_usr;
    public:
    bool check_logged();
    Autorization(std::string path):path{path}{std::filesystem::create_directory(path);}
    ~Autorization(){};
    void register_user(std::string& name,std::string& password);
    void login_user(std::string& name,std::string& password);
    void logout();
    unsigned int get_current_id(){return current_id;}
    User& get_current_user(){return current_usr;}
};

#endif //LOGIN
