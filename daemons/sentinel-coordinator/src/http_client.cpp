#include "http_client.hpp"

#include <arpa/inet.h>
#include <fcntl.h>
#include <netdb.h>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>

#include <chrono>
#include <cerrno>
#include <algorithm>
#include <cstdlib>
#include <cstring>

namespace sentinel
{

namespace
{
struct Fd
{
    int fd = -1;
    ~Fd() { if (fd >= 0) ::close(fd); }
};

bool waitFor(int fd, short events, int timeoutMs)
{
    pollfd p{fd, events, 0};
    int r;
    do { r = ::poll(&p, 1, timeoutMs); } while (r < 0 && errno == EINTR);
    return r > 0;
}
} // namespace

HttpResponse httpRequest(const std::string& hostPort, const std::string& method, const std::string& path, const std::string& body, int timeoutMs)
{
    HttpResponse res;
    // One deadline for the whole exchange (connect, send and receive together): a peer that answers a byte at a time cannot hold the caller for longer than 3 x timeoutMs.
    const auto deadline = std::chrono::steady_clock::now() + std::chrono::milliseconds(3LL * timeoutMs);
    auto left = [&]() {
        auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(deadline - std::chrono::steady_clock::now()).count();
        return static_cast<int>(std::max<long long>(0, std::min<long long>(ms, timeoutMs)));
    };
    auto colon = hostPort.rfind(':');
    if (colon == std::string::npos) { res.error = "address must be host:port"; return res; }
    std::string host = hostPort.substr(0, colon), port = hostPort.substr(colon + 1);
    addrinfo hints{}, *ai = nullptr;
    hints.ai_family = AF_INET;
    hints.ai_socktype = SOCK_STREAM;
    if (::getaddrinfo(host.c_str(), port.c_str(), &hints, &ai) != 0 || !ai) { res.error = "cannot resolve " + host; return res; }
    Fd s;
    s.fd = ::socket(ai->ai_family, ai->ai_socktype, 0);
    if (s.fd < 0) { ::freeaddrinfo(ai); res.error = std::string("socket: ") + std::strerror(errno); return res; }
    ::fcntl(s.fd, F_SETFL, ::fcntl(s.fd, F_GETFL) | O_NONBLOCK);
    int c = ::connect(s.fd, ai->ai_addr, ai->ai_addrlen);
    ::freeaddrinfo(ai);
    if (c < 0 && errno != EINPROGRESS) { res.error = std::string("connect: ") + std::strerror(errno); return res; }
    if (c < 0)
    {
        if (!waitFor(s.fd, POLLOUT, left())) { res.error = "connect timed out"; return res; }
        int err = 0;
        socklen_t len = sizeof err;
        ::getsockopt(s.fd, SOL_SOCKET, SO_ERROR, &err, &len);
        if (err) { res.error = std::string("connect: ") + std::strerror(err); return res; }
    }
    std::string req = method + " " + path + " HTTP/1.1\r\nHost: " + hostPort + "\r\nConnection: close\r\nContent-Type: application/json\r\nContent-Length: " +
                      std::to_string(body.size()) + "\r\nX-Sentinel-Who: sentinel-coordinator\r\n\r\n" + body;
    for (size_t off = 0; off < req.size();)
    {
        if (!waitFor(s.fd, POLLOUT, left())) { res.error = "send timed out"; return res; }
        ssize_t n = ::send(s.fd, req.data() + off, req.size() - off, 0);
        if (n < 0 && errno != EAGAIN && errno != EINTR) { res.error = std::string("send: ") + std::strerror(errno); return res; }
        if (n > 0) off += static_cast<size_t>(n);
    }
    std::string raw;
    char buf[2048];
    for (;;)
    {
        if (!waitFor(s.fd, POLLIN, left())) { res.error = "receive timed out"; return res; }
        ssize_t n = ::recv(s.fd, buf, sizeof buf, 0);
        if (n < 0 && (errno == EAGAIN || errno == EINTR)) continue;
        if (n <= 0) break;
        raw.append(buf, static_cast<size_t>(n));
        if (raw.size() > (1u << 20)) { res.error = "answer too large"; return res; }
        if (std::chrono::steady_clock::now() >= deadline) { res.error = "answer too slow (overall deadline)"; return res; }
    }
    auto sp = raw.find(' ');
    auto hdrEnd = raw.find("\r\n\r\n");
    if (raw.compare(0, 5, "HTTP/") != 0 || sp == std::string::npos || hdrEnd == std::string::npos) { res.error = "not an HTTP answer"; return res; }
    res.status = std::atoi(raw.c_str() + sp + 1);
    res.body = raw.substr(hdrEnd + 4);
    return res;
}

} // namespace sentinel
