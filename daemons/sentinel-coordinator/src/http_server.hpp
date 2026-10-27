// http_server.hpp — a tiny HTTP/1.1 server (GET only, one request per connection), used by the pair service and the metrics exporter.
// Plain English: lets a small BMC service answer a few fixed questions over the network ("are you alive and in charge?", "what are your numbers?") without a
// web library: a few dozen lines on plain sockets, so the safety path has little code in it. Plain HTTP on the bench network or loopback only.
// Limits: no TLS, no authentication, no keep-alive; a real deployment needs an authenticated link (ADR 0041, "What a real pair needs"; ADR 0042 for the exporter).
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
    /// Content-Type of every answer (default JSON); set before start().
    void setContentType(std::string t) { contentType_ = std::move(t); }
    void stop();
    int port() const { return port_; }

  private:
    void loop();
    int fd_ = -1;
    int port_ = 0;
    std::atomic<bool> running_{false};
    std::thread thread_;
    Handler handler_;
    std::string contentType_ = "application/json";
};

} // namespace sentinel
