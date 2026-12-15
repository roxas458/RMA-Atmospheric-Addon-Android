#include "resource_index.hpp"
#include <algorithm>
#include <stdexcept>
#include <set>

namespace rma {
std::string resource_key(const fs::path& relative) {
    if (relative.empty() || relative.is_absolute() || relative.has_root_name())
        throw std::invalid_argument("Invalid resource path");
    for (const auto& part : relative)
        if (part == "." || part == "..")
            throw std::invalid_argument("Invalid resource component");
    auto key = relative.generic_u8string();
    for (char& ch : key) {
        if (ch == '\\' || ch == ':') throw std::invalid_argument("Invalid resource separator");
        if (ch >= 'A' && ch <= 'Z') ch = static_cast<char>(ch + ('a' - 'A'));
    }
    return key;
}

static void layer(Index& out, const fs::path& root) {
    if (!fs::is_directory(root) || fs::is_symlink(root))
        throw std::runtime_error("Invalid resource root: " + root.string());
    std::map<std::string, fs::path> local;
    const auto loose = root / "gamedata";
    if (fs::is_symlink(loose)) throw std::runtime_error("Symlink gamedata is not supported");
    if (fs::exists(loose)) {
        if (!fs::is_directory(loose)) throw std::runtime_error("gamedata is not a directory");
        for (const auto& e : fs::recursive_directory_iterator(loose)) {
            if (e.is_symlink()) throw std::runtime_error("Symlink in gamedata: " + e.path().string());
            if (!e.is_regular_file()) continue;
            const auto key = resource_key(e.path().lexically_relative(loose));
            if (!local.emplace(key, e.path()).second)
                throw std::runtime_error("Case collision: " + key);
        }
    }
    for (const auto& entry : local) out.loose.insert_or_assign(entry.first, entry.second);
    std::map<std::string, fs::path> archives;
    for (const auto& e : fs::directory_iterator(root)) {
        if (e.is_symlink() || !e.is_regular_file()) continue;
        const auto key = resource_key(e.path().filename());
        if (key.rfind("gamedata.db", 0) != 0) continue;
        if (!archives.emplace(key, e.path()).second)
            throw std::runtime_error("Archive case collision: " + key);
    }
    for (const auto& entry : archives) out.archives.push_back(entry.second);
}

Index build_index(const fs::path& base, const fs::path& mod) {
    Index result;
    layer(result, base);
    if (result.archives.empty()) throw std::runtime_error("Base game archives not found");
    if (!fs::equivalent(base, mod)) layer(result, mod);
    return result;
}
}
