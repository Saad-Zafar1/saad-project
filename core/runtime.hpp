#pragma once
#include <pthread.h>
#include <condition_variable>
#include <cerrno>
#include <cstring>
#include <deque>
#include <mutex>
#include <stdexcept>
#include <string>
#include <utility>

inline void checked(int result, const char* action) {
    if (result != 0) throw std::runtime_error(std::string(action) + ": " + std::strerror(result));
}

inline void join(pthread_t thread) {
    checked(pthread_join(thread, nullptr), "pthread_join");
}

template<class T>
class Queue {
    std::mutex lock;
    std::condition_variable ready;
    std::deque<T> items;
    bool closed = false;
    const std::size_t limit;
public:
    explicit Queue(std::size_t capacity): limit(capacity) {}

    bool push(T value) {
        {
            std::lock_guard<std::mutex> guard(lock);
            if (closed || items.size() == limit) return false;
            items.push_back(std::move(value));
        }
        ready.notify_one();
        return true;
    }

    bool pop(T& value) {
        std::unique_lock<std::mutex> guard(lock);
        ready.wait(guard, [&] { return closed || !items.empty(); });
        if (items.empty()) return false;
        value = std::move(items.front());
        items.pop_front();
        return true;
    }

    void close() {
        {
            std::lock_guard<std::mutex> guard(lock);
            closed = true;
        }
        ready.notify_all();
    }
};
