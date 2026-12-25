#include <algorithm>
#include <iostream>
#include <sstream>
#include <unordered_map>

int main() {
    std::string line;
    while (std::getline(std::cin, line)) {
        std::istringstream input(line);
        std::unordered_map<int, int> state;
        int balance = 10;
        int op, key, arg;
        bool first = true;
        while (input >> op >> key >> arg) {
            int value;
BODY
            if (!first) std::cout << ' ';
            first = false;
            std::cout << value;
        }
        std::cout << '\n';
    }
}
