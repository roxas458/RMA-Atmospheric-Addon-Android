#include "resource_index.hpp"
#include <iostream>

int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "usage: rma-index BASE_DIR MOD_DIR\n";
        return 2;
    }
    try {
        auto index = rma::build_index(argv[1], argv[2]);
        std::cout << "archives=" << index.archives.size() << "\n";
        std::cout << "loose=" << index.loose.size() << "\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << "\n";
        return 1;
    }
}
