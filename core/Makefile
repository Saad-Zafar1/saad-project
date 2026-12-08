CXX ?= g++
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -Wpedantic -Werror
TARGET = campusbook
SOURCES = main.cpp booking.cpp demo.cpp daemon.cpp

.PHONY: all test clean
all: $(TARGET)

$(TARGET): $(SOURCES) booking.hpp runtime.hpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -pthread $(SOURCES) $(LDFLAGS) -o $@

test: $(TARGET)
	sh test.sh

clean:
	rm -f $(TARGET)
