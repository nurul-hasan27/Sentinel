// Stand-in for phosphor-logging lg2: log calls do nothing in the fuzz build.
#pragma once
namespace lg2shim { template <class... A> void error(const char*, A&&...) {} template <class... A> void info(const char*, A&&...) {}
                    template <class... A> void debug(const char*, A&&...) {} template <class... A> void warning(const char*, A&&...) {} }
#define PHOSPHOR_LOG2_USING using lg2shim::error; using lg2shim::info; using lg2shim::debug; using lg2shim::warning
