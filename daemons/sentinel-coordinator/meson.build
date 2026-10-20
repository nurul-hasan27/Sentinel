project(
    'sentinel-coordinator',
    'cpp',
    version: '0.1',
    meson_version: '>=1.2.0',
    default_options: ['cpp_std=c++23', 'warning_level=3', 'werror=true'],
)

json_dep = dependency('nlohmann_json', include_type: 'system')
ssl_dep = dependency('openssl')

core_src = files('src/ledger.cpp', 'src/rules.cpp', 'src/coordinator.cpp', 'src/crypto.cpp')
core = static_library(
    'sentinel-core',
    core_src,
    dependencies: [json_dep, ssl_dep],
    include_directories: include_directories('src'),
)
core_dep = declare_dependency(
    link_with: core,
    include_directories: include_directories('src'),
    dependencies: [json_dep, ssl_dep],
)

# The D-Bus daemon only builds on the BMC (Yocto): sdbusplus is Linux-only.
if get_option('daemon').allowed()
    sdbus_dep = dependency('sdbusplus')
    executable(
        'sentinel-coordinator',
        'src/main.cpp',
        dependencies: [core_dep, sdbus_dep],
        install: true,
    )
    install_data('rules/rules.json', install_dir: get_option('sysconfdir') / 'sentinel')
endif

executable(
    'sentinel-ledger-tool',
    'src/ledger_tool.cpp',
    dependencies: [core_dep],
    install: get_option('daemon').allowed(),
)

if get_option('tests').allowed()
    gtest_dep = dependency('gtest', main: true)
    test(
        'unit',
        executable(
            'unit-tests',
            'test/ledger_test.cpp',
            'test/rules_test.cpp',
            'test/coordinator_test.cpp',
            dependencies: [core_dep, gtest_dep],
            cpp_args: ['-DSENTINEL_RULES_JSON="' + meson.current_source_dir() / 'rules/rules.json' + '"'],
        ),
    )
endif
