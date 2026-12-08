#include "booking.hpp"
#include "runtime.hpp"
#include <array>
#include <csignal>
#include <cstring>
#include <fstream>
#include <iostream>
#include <poll.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/un.h>
#include <unistd.h>

namespace {
volatile std::sig_atomic_t stopping = 0;
void stop(int) { stopping = 1; }

void diagnostic(const char* action) {
    const int error = errno;
    std::cerr << action << ": " << std::strerror(error) << '\n';
}

class FileDescriptor {
    int value;
public:
    explicit FileDescriptor(int fd): value(fd) {}
    ~FileDescriptor() { if (value >= 0 && close(value) != 0) diagnostic("close"); }
    FileDescriptor(const FileDescriptor&) = delete;
    int get() const { return value; }
};

class LogWriter {
    std::ofstream stream;
    Queue<std::string> entries{2048};
    std::mutex lock;
    std::condition_variable drained;
    bool finished = false;

    static void* write(void* context) {
        auto& logger = *static_cast<LogWriter*>(context);
        std::string line;
        while (logger.entries.pop(line)) logger.stream << line << '\n' << std::flush;
        if (!logger.stream) std::cerr << "Action log write failed\n";
        {
            std::lock_guard<std::mutex> guard(logger.lock);
            logger.finished = true;
            logger.drained.notify_one();
        }
        return nullptr;
    }
public:
    explicit LogWriter(const std::string& path): stream(path, std::ios::app) {
        if (!stream) throw std::runtime_error("Could not open action log");
        pthread_t thread;
        checked(pthread_create(&thread, nullptr, write, this), "pthread_create logger");
        const int result = pthread_detach(thread);
        if (result != 0) {
            entries.close();
            join(thread);
            checked(result, "pthread_detach");
        }
    }

    void add(const std::string& message) {
        if (!entries.push(message)) std::cerr << "Action log queue full: " << message << '\n';
    }

    ~LogWriter() {
        entries.close();
        std::unique_lock<std::mutex> guard(lock);
        drained.wait(guard, [&] { return finished; });
    }
};

bool read_line(int fd, std::string& line) {
    while (line.size() <= 512) {
        char bytes[128];
        const auto count = recv(fd, bytes, sizeof bytes, 0);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) return false;
        const char* newline = static_cast<const char*>(std::memchr(bytes, '\n', count));
        const auto length = newline ? newline - bytes : count;
        line.append(bytes, length);
        if (newline) return line.size() <= 512;
    }
    return false;
}

void reply(int fd, std::string message) {
    message += '\n';
    std::size_t offset = 0;
    while (offset < message.size()) {
        const auto count = send(fd, message.data() + offset, message.size() - offset, MSG_NOSIGNAL);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) {
            if (count < 0) diagnostic("send");
            return;
        }
        offset += static_cast<std::size_t>(count);
    }
}

struct Service {
    campus::BookingEngine engine;
    Queue<int> backlog{128};
    LogWriter log;
    explicit Service(const std::string& path): log(path) {}
};

void* process(void* context) {
    auto& service = *static_cast<Service*>(context);
    int raw;
    while (service.backlog.pop(raw)) {
        FileDescriptor client(raw);
        std::string line;
        const bool read = read_line(raw, line);
        const auto result = read ? service.engine.handle(line) : "INVALID";
        if (line != "PING") service.log.add("booking decision=" + result);
        reply(client.get(), result);
    }
    return nullptr;
}

void require(int result, const char* action) {
    if (result < 0) checked(errno, action);
}

bool set_timeouts(int fd) {
    const timeval timeout{2, 0};
    if (setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof timeout) != 0 ||
        setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof timeout) != 0) {
        diagnostic("setsockopt");
        return false;
    }
    return true;
}
}

int serve(const std::string& path, const std::string& log_path) {
    sockaddr_un address{};
    if (path.empty() || path.size() >= sizeof address.sun_path)
        throw std::runtime_error("Invalid Unix socket path");
    address.sun_family = AF_UNIX;
    std::memcpy(address.sun_path, path.c_str(), path.size() + 1);

    struct stat previous{};
    if (lstat(path.c_str(), &previous) == 0) {
        if (!S_ISSOCK(previous.st_mode)) throw std::runtime_error("Socket path already exists");
        FileDescriptor probe(socket(AF_UNIX, SOCK_STREAM, 0));
        require(probe.get(), "probe socket");
        if (connect(probe.get(), reinterpret_cast<sockaddr*>(&address), sizeof address) == 0)
            throw std::runtime_error("A daemon is already listening");
        if (errno != ECONNREFUSED) require(-1, "probe connect");
        require(unlink(path.c_str()), "unlink stale socket");
    } else if (errno != ENOENT) require(-1, "lstat");

    struct sigaction action{};
    action.sa_handler = stop;
    require(sigemptyset(&action.sa_mask), "sigemptyset");
    require(sigaction(SIGINT, &action, nullptr), "sigaction SIGINT");
    require(sigaction(SIGTERM, &action, nullptr), "sigaction SIGTERM");

    Service service(log_path);
    FileDescriptor listener(socket(AF_UNIX, SOCK_STREAM, 0));
    require(listener.get(), "socket");
    require(bind(listener.get(), reinterpret_cast<sockaddr*>(&address), sizeof address), "bind");
    struct UnlinkSocket {
        const std::string& name;
        ~UnlinkSocket() { if (unlink(name.c_str()) != 0 && errno != ENOENT) diagnostic("unlink"); }
    } cleanup{path};
    require(chmod(path.c_str(), 0660), "chmod");
    require(listen(listener.get(), 128), "listen");

    std::array<pthread_t, 8> workers{};
    std::size_t created = 0;
    int status = 0;
    for (; created < workers.size(); ++created) {
        status = pthread_create(&workers[created], nullptr, process, &service);
        if (status != 0) break;
    }
    if (status == 0) std::cout << "CampusBook listening at " << path << std::endl;
    int loop_status = 0;
    while (!stopping && status == 0) {
        pollfd wanted{listener.get(), POLLIN, 0};
        const int ready = poll(&wanted, 1, 250);
        if (ready < 0 && errno == EINTR) continue;
        if (ready < 0 || (ready && !(wanted.revents & POLLIN))) {
            loop_status = ready < 0 ? errno : EIO;
            break;
        }
        if (!ready) continue;
        const int client = accept(listener.get(), nullptr, nullptr);
        if (client < 0 && errno == EINTR) continue;
        if (client < 0) {
            loop_status = errno;
            break;
        }
        if (!set_timeouts(client) || !service.backlog.push(client)) {
            FileDescriptor rejected(client);
        }
    }
    service.backlog.close();
    for (std::size_t i = 0; i < created; ++i) join(workers[i]);
    checked(status, "pthread_create worker");
    checked(loop_status, "listen loop");
    return 0;
}
