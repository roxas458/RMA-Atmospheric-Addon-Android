#include "resource_index.hpp"
#include <chrono>
#include <fstream>
#include <iostream>

namespace fs = std::filesystem;
int main() {
    const auto root = fs::temp_directory_path() / ("rma-index-test-" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    if (!fs::create_directory(root)) return 1;
    struct Cleanup { fs::path path; ~Cleanup() { std::error_code ec; fs::remove_all(path, ec); } } cleanup{root};
    auto base = root / "base";
    auto mod = root / "mod";
    fs::create_directories(base / "gamedata" / "config");
    fs::create_directories(mod / "gamedata" / "CONFIG");
    std::ofstream(base / "gamedata.db0") << "synthetic";
    std::ofstream(base / "gamedata/config/test.ltx") << "base";
    std::ofstream(mod / "gamedata/CONFIG/TEST.LTX") << "overlay";
    auto index = rma::build_index(base, mod);
    if (index.archives.size() != 1 || index.loose.size() != 1 ||
        index.loose.at("config/test.ltx") != mod / "gamedata/CONFIG/TEST.LTX") return 2;
    try { rma::resource_key("../outside"); return 3; } catch (const std::invalid_argument&) {}
    fs::remove(base / "gamedata.db0");
    try { rma::build_index(base, mod); return 4; } catch (const std::runtime_error&) {}
    std::cout << "resource index fixture passed\n";
    return 0;
}
