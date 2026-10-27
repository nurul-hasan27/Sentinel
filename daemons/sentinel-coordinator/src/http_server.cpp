#include "http_server.hpp"

#include <arpa/inet.h>
#include <netinet/in.h>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>

#include <cstring>
#include <stdexcept>

namespace sentinel
{

void HttpServer::start(const std::string& bindAddr, int port, Handler handler)
{
    handler_ = std::move(handler);
    fd_ = ::socket(AF_INET, SOCK_STREAM, 0);
    if (fd_ < 0) throw std::runtime_error("socket failed");
    int one = 1;
    ::setsockopt(fd_, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(static_cast<uint16_t>(port));
    if (::inet_pton(AF_INET, bindAddr.c_str(), &a.sin_addr) != 1) throw std::runtime_error("bad bind address " + bindAddr);
    if (::bind(fd_, reinterpret_cast<sockaddr*>(&a), sizeof a) != 0 || ::listen(fd_, 8) != 0)
    {
        ::close(fd_);
        fd_ = -1;
        throw std::runtime_error("cannot listen on " + bindAddr + ":" + std::to_string(port) + ": " + std::strerror(errno));
    }
    socklen_t len = sizeof a;
    ::getsockname(fd_, reinterpret_cast<sockaddr*>(&a), &len);
    port_ = ntohs(a.sin_port);
    running_ = true;
    thread_ = std::thread([this] { loop(); });
}

void HttpServer::stop()
{
    running_ = false;
    if (thread_.joinable()) thread_.join();
    if (fd_ >= 0)
    {
        ::close(fd_);
        fd_ = -1;
    }
}

void HttpServer::loop()
{
    while (running_)
    {
        pollfd p{fd_, POLLIN, 0};
        if (::poll(&p, 1, 200) <= 0) continue;
        int c = ::accept(fd_, nullptr, nullptr);
        if (c < 0) continue;
        timeval tv{2, 0};
        ::setsockopt(c, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
        ::setsockopt(c, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof tv);
        std::string req;
        char buf[1024];
        while (req.find("\r\n\r\n") == std::string::npos && req.size() < 8192)
        {
            ssize_t n = ::recv(c, buf, sizeof buf, 0);
            if (n <= 0) break;
            req.append(buf, static_cast<size_t>(n));
        }
        std::pair<int, std::string> resp{400, "{\"error\":\"bad request\"}"};
        if (req.rfind("GET ", 0) == 0)
        {
            auto end = req.find(' ', 4);
            if (end != std::string::npos)
            {
                try
                {
                    resp = handler_(req.substr(4, end - 4));
                }
                catch (const std::exception& e)
                {
                    resp = {500, std::string("{\"error\":\"") + "internal" + "\"}"};
                }
            }
        }
        const char* reason = resp.first == 200 ? "OK" : (resp.first == 404 ? "Not Found" : "Error");
        std::string out = "HTTP/1.1 " + std::to_string(resp.first) + " " + reason + "\r\nContent-Type: " + contentType_ + "\r\nContent-Length: " +
                          std::to_string(resp.second.size()) + "\r\nConnection: close\r\n\r\n" + resp.second;
        size_t sent = 0;
        while (sent < out.size())
        {
            ssize_t n = ::send(c, out.data() + sent, out.size() - sent, 0);
            if (n <= 0) break;
            sent += static_cast<size_t>(n);
        }
        ::close(c);
    }
}

} // namespace sentinel
