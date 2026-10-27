// http_server.hpp — a tiny HTTP/1.1 server for the two BMCs to talk to each other (GET only, one request per connection).
// Plain English: each BMC answers three short questions from its partner: "are you alive and in charge?", "send me the ledger lines I lack", and "what is
// your state?" No web library: a few dozen lines on plain sockets, so the safety path has little code in it. Plain HTTP on the bench network only.
// Limits: no TLS, no authentication, bench-network only; the ledger lines it serves are not secret but a real pair needs an authenticated link
// (ADR 0041, "What a real pair needs").
#pragma once
#include <atomic>
#include <functional>
#include <string>
#include <thread>
#include <utility>

namespace sentinel
{

class HttpServer
{
  public:
    /// handler(target) -> {status, json body}; target is the request path with the query string.
    using Handler = std::function<std::pair<int, std::string>(const std::string& target)>;
    HttpServer() = default;
    ~HttpServer() { stop(); }
    HttpServer(const HttpServer&) = delete;
    HttpServer& operator=(const HttpServer&) = delete;
    /// Binds `bindAddr:port` (port 0 = any free port; see port()) and starts the serving thread. Throws std::runtime_error if it cannot bind.
    void start(const std::string& bindAddr, int port, Handler handler);
    void stop();
    int port() const { return port_; }

  private:
    void loop();
    int fd_ = -1;
    int port_ = 0;
    std::atomic<bool> running_{false};
    std::thread thread_;
    Handler handler_;
};

} // namespace sentinel
