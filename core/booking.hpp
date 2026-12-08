#pragma once
#include <array>
#include <mutex>
#include <string>

namespace campus {
constexpr int resource_count = 6;
using Counts = std::array<int, 3>;
constexpr Counts capacity{2, 2, 2};
constexpr int catalog_mask = (1 << resource_count) - 1;

class BookingEngine {
    std::array<std::mutex, resource_count> resource_locks;
public:
    std::string handle(const std::string& line);
};
}
