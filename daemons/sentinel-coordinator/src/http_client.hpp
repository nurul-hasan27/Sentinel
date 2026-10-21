// http_client.hpp — a tiny blocking HTTP/1.1 client with timeouts (plain HTTP, local bench addresses only).
// Plain English: lets the Coordinator tell the cooling-unit simulator "close the valve" and read the answer back,
// without pulling in a web library. Every call has a hard time limit, so an unreachable unit cannot freeze the Coordinator.
#pragma once
#include <string>

namespace sentinel
{

struct HttpResponse
{
    int status = 0;      // 0 = no answer (see error)
    std::string body;
    std::string error;   // empty when an answer arrived
};

/// `hostPort` like "10.0.2.2:8070". `timeoutMs` applies to connect, send and receive each.
HttpResponse httpRequest(const std::string& hostPort, const std::string& method, const std::string& path, const std::string& body, int timeoutMs);

} // namespace sentinel
