#include "booking.hpp"
#include <sstream>
#include <vector>

namespace campus {
namespace {
struct Claim {
    Counts allocated;
    Counts maximum;
};

Counts quantities(int mask) {
    Counts counts{};
    for (int i = 0; i < resource_count; ++i)
        if (mask & (1 << i)) ++counts[i / 2];
    return counts;
}

bool read_claim(std::istream& in, int mask, Claim& claim) {
    claim.allocated = quantities(mask);
    for (int i = 0; i < 3; ++i) {
        if (!(in >> claim.maximum[i]) || claim.maximum[i] < claim.allocated[i] ||
            claim.maximum[i] > capacity[i]) return false;
    }
    return true;
}

bool safe_sequence(const std::vector<Claim>& claims, int occupied) {
    Counts work = capacity;
    const Counts used = quantities(occupied);
    for (int i = 0; i < 3; ++i) work[i] -= used[i];
    std::vector<bool> finished(claims.size());
    std::size_t done = 0;
    while (done < claims.size()) {
        const auto previous = done;
        for (std::size_t j = 0; j < claims.size(); ++j) {
            if (finished[j]) continue;
            const auto& claim = claims[j];
            bool can_finish = true;
            for (int i = 0; i < 3; ++i)
                if (claim.maximum[i] - claim.allocated[i] > work[i]) can_finish = false;
            if (!can_finish) continue;
            for (int i = 0; i < 3; ++i) work[i] += claim.allocated[i];
            finished[j] = true;
            ++done;
        }
        if (previous == done) return false;
    }
    return true;
}
}

std::string BookingEngine::handle(const std::string& line) {
    if (line == "PING") return "OK";
    std::istringstream in(line);
    std::string command;
    int requested, count;
    Claim candidate{};
    if (!(in >> command >> requested) || command != "CHECK" || requested < 1 ||
        requested > catalog_mask || !read_claim(in, requested, candidate) ||
        !(in >> count) || count < 0 || count > resource_count) return "INVALID";

    std::vector<Claim> claims;
    int occupied = 0;
    for (int row = 0; row < count; ++row) {
        int mask;
        Claim current{};
        if (!(in >> mask) || mask < 1 || mask > catalog_mask || (occupied & mask) ||
            !read_claim(in, mask, current)) return "INVALID";
        occupied |= mask;
        claims.push_back(current);
    }
    std::string extra;
    if (in >> extra) return "INVALID";

    // Lock physical resources in ascending ID order for every request.
    std::vector<std::unique_lock<std::mutex>> locked;
    for (int i = 0; i < resource_count; ++i)
        if ((occupied | requested) & (1 << i)) locked.emplace_back(resource_locks[i]);

    if (occupied & requested) return "BUSY";
    claims.push_back(candidate);
    return safe_sequence(claims, occupied | requested) ? "GRANTED" : "UNSAFE";
}
}
