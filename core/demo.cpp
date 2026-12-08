#include "runtime.hpp"
#include <array>
#include <atomic>
#include <chrono>
#include <iostream>
#include <random>
#include <thread>
#include <vector>

namespace {
constexpr int slots = 20;
struct Race {
    std::array<std::atomic<int>, slots> owners{};
    std::array<std::mutex, slots> locks;
    std::mutex gate_lock;
    std::condition_variable gate;
    bool started = false;
    bool abort = false;
    int target;
    int arrived = 0;
    bool safe;
    std::atomic<int> granted{0};
    std::atomic<int> busy{0};
    Race(int count, bool with_locks): target(count), safe(with_locks) {
        for (auto& owner : owners) std::atomic_init(&owner, 0);
    }
};

struct Request { Race* race; int number; };

void* compete(void* context) {
    auto& request = *static_cast<Request*>(context);
    Race& race = *request.race;
    {
        std::unique_lock<std::mutex> lock(race.gate_lock);
        race.gate.wait(lock, [&] { return race.started; });
        if (race.abort) return nullptr;
    }

    const int slot = request.number % slots;
    std::unique_lock<std::mutex> guard(race.locks[slot], std::defer_lock);
    if (race.safe) guard.lock();
    const bool available = race.owners[slot].load() == 0;
    if (!race.safe) {
        // Deliberately split the check from the write. All reads finish first.
        // Atomics keep this an observable logical race without undefined behavior.
        std::unique_lock<std::mutex> lock(race.gate_lock);
        if (++race.arrived == race.target) race.gate.notify_all();
        else race.gate.wait(lock, [&] { return race.arrived == race.target; });
    }
    if (available) {
        race.owners[slot].store(request.number + 1);
        ++race.granted;
    } else {
        ++race.busy;
    }
    return nullptr;
}

struct NoticeBoard {
    Queue<std::string> posts{128};
    std::mutex lock;
    std::vector<std::string> notices{"Welcome to CampusBook"};
};

void* process_posts(void* context) {
    auto& board = *static_cast<NoticeBoard*>(context);
    std::string notice;
    while (board.posts.pop(notice)) {
        std::lock_guard<std::mutex> guard(board.lock);
        board.notices.push_back(notice);
        std::cout << "worker posted: " << notice << '\n';
    }
    return nullptr;
}

struct Student { NoticeBoard* board; int id; };

void* study(void* context) {
    auto& student = *static_cast<Student*>(context);
    auto& board = *student.board;
    std::minstd_rand random(student.id);
    for (int i = 0; i < 3; ++i) {
        if (i == 0 || random() % 2 == 0) {
            if (!board.posts.push("Student " + std::to_string(student.id) +
                                  ", activity " + std::to_string(i + 1))) {
                std::lock_guard<std::mutex> guard(board.lock);
                std::cerr << "Notice queue is full\n";
            }
        } else {
            std::lock_guard<std::mutex> guard(board.lock);
            std::cout << "Student " << student.id << " reads " << board.notices.size()
                      << " notices\n";
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(350));
    }
    pthread_exit(nullptr);
}
}

int run_race(int count, bool safe) {
    Race race(count, safe);
    std::vector<Request> requests(count);
    std::vector<pthread_t> threads(count);
    pthread_attr_t attributes;
    checked(pthread_attr_init(&attributes), "pthread_attr_init");
    const int stack_status = pthread_attr_setstacksize(&attributes, 256 * 1024);
    if (stack_status != 0) {
        checked(pthread_attr_destroy(&attributes), "pthread_attr_destroy");
        checked(stack_status, "pthread_attr_setstacksize");
    }
    int created = 0;
    int status = 0;
    const auto start = std::chrono::steady_clock::now();
    for (; created < count; ++created) {
        requests[created] = {&race, created};
        status = pthread_create(&threads[created], &attributes, compete, &requests[created]);
        if (status != 0) break;
    }
    const int destroyed = pthread_attr_destroy(&attributes);
    {
        std::lock_guard<std::mutex> lock(race.gate_lock);
        race.abort = status != 0;
        race.started = true;
    }
    race.gate.notify_all();
    for (int i = 0; i < created; ++i) join(threads[i]);
    checked(status, "pthread_create");
    checked(destroyed, "pthread_attr_destroy");

    int occupied = 0;
    for (const auto& owner : race.owners) occupied += owner.load() != 0;
    const auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(
        std::chrono::steady_clock::now() - start).count();
    std::cout << "mode=" << (safe ? "safe" : "unsafe") << " requests=" << count
              << " slots=" << slots << " granted=" << race.granted << " busy=" << race.busy
              << " occupied=" << occupied << " duplicate_grants=" << race.granted - occupied
              << " elapsed_ms=" << elapsed << '\n';
    const bool passed = safe ? race.granted == occupied : race.granted > occupied;
    return passed ? 0 : 1;
}

int run_students(int count) {
    NoticeBoard board;
    std::vector<Student> students(count);
    std::vector<pthread_t> threads(count);
    pthread_t worker;
    checked(pthread_create(&worker, nullptr, process_posts, &board), "pthread_create worker");
    int created = 0;
    int status = 0;
    for (; created < count; ++created) {
        students[created] = {&board, created + 1};
        status = pthread_create(&threads[created], nullptr, study, &students[created]);
        if (status != 0) break;
    }
    for (int i = 0; i < created; ++i) join(threads[i]);
    board.posts.close();
    join(worker);
    checked(status, "pthread_create student");
    std::cout << "students=" << count << " notices=" << board.notices.size() << '\n';
    return 0;
}
