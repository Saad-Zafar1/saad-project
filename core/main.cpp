#include "booking.hpp"
#include <exception>
#include <iostream>
#include <string>

int run_students(int count);
int run_race(int count, bool safe);
int serve(const std::string& address, const std::string& log_path);

int count_from(const std::string& value, int minimum, int maximum) {
    std::size_t consumed = 0;
    int number = std::stoi(value, &consumed);
    if (consumed != value.size() || number < minimum || number > maximum)
        throw std::invalid_argument("thread count out of range");
    return number;
}

int main(int argc, char* argv[]) {
    try {
        const std::string mode = argc >= 2 ? argv[1] : "";
        if (mode == "--check" && argc == 2) {
            campus::BookingEngine engine;
            std::string line;
            bool read = false;
            bool valid = true;
            while (std::getline(std::cin, line)) {
                read = true;
                const auto result = engine.handle(line);
                valid = valid && result != "INVALID";
                std::cout << result << '\n';
            }
            if (!read) std::cerr << "Expected at least one protocol line\n";
            return read && valid && !std::cin.bad() ? 0 : 2;
        }
        if (mode == "--students" && argc <= 3)
            return run_students(argc == 3 ? count_from(argv[2], 1, 30) : 6);
        if (mode == "--race" && argc >= 3 && argc <= 4) {
            const std::string variant = argv[2];
            if (variant == "safe" || variant == "unsafe")
                return run_race(argc == 4 ? count_from(argv[3], 21, 500) : 500,
                                variant == "safe");
        }
        if (mode == "--serve" && argc == 4) return serve(argv[2], argv[3]);
        std::cerr << "Usage: campusbook --check | --students [1-30] | "
                     "--race safe|unsafe [21-500] | --serve SOCKET LOGFILE\n";
        return 2;
    } catch (const std::exception& error) {
        std::cerr << "campusbook: " << error.what() << '\n';
        return 2;
    }
}
