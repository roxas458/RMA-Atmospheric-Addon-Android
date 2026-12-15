#pragma once
#include <filesystem>
#include <map>
#include <string>
#include <vector>

namespace rma {
namespace fs = std::filesystem;
struct Index {
    std::map<std::string, fs::path> loose;
    std::vector<fs::path> archives;
};
// Index only; archive decoding remains the responsibility of X-Ray.
Index build_index(const fs::path& base, const fs::path& mod);
std::string resource_key(const fs::path& relative);
}
