cmake_minimum_required(VERSION 3.20)
project(Example)

set(CMAKE_CXX_STANDARD 20)

find_package(MacEngine REQUIRED)

add_executable(Example main.cpp)
target_link_libraries(Example PRIVATE MacEngine::MacEngine)
