ssl_dep = dependency('openssl')

core_src = files('src/ledger.cpp', 'src/rules.cpp', 'src/coordinator.cpp', 'src/crypto.cpp', 'src/keystore.cpp', 'src/cper_summary.cpp', 'src/refvals.cpp', 'src/release.cpp', 'src/approvals.cpp', 'src/witness.cpp', 'src/http_client.cpp', 'src/actuators.cpp', 'src/blindwindow.cpp', 'src/http_server.cpp')
core = static_library(
    'sentinel-core',
    core_src,
    dependencies: [json_dep, ssl_dep, decode_dep],
    include_directories: include_directories('src'),
)
core_dep = declare_dependency(
    link_with: core,
    include_directories: include_directories('src'),
    dependencies: [json_dep, ssl_dep, decode_dep],
)

# The D-Bus daemon only builds on the BMC (Yocto): sdbusplus is Linux-only.
if get_option('daemon').allowed()
    sdbus_dep = dependency('sdbusplus')
    boost_dep = dependency('boost')
    journal_dep = dependency('libsystemd')
    executable(
        'sentinel-coordinator',
        'src/main.cpp',
        dependencies: [core_dep, sdbus_dep, boost_dep, journal_dep],
        install: true,
    )
    install_data('dbus/xyz.openbmc_project.Sentinel.Coordinator.conf', install_dir: get_option('datadir') / 'dbus-1' / 'system.d')
    install_data('systemd/sentinel-coordinator.service', install_dir: dependency('systemd').get_variable('systemd_system_unit_dir'))
    install_data('rules/rules.json', install_dir: get_option('sysconfdir') / 'sentinel')
endif

executable(
    'sentinel-ledger-tool',
    'src/ledger_tool.cpp',
    dependencies: [core_dep],
    install: get_option('daemon').allowed(),
)

executable('sentinel-refvals-tool', 'src/refvals_tool.cpp', dependencies: [core_dep], install: get_option('daemon').allowed())
executable('sentinel-release-tool', 'src/release_tool.cpp', dependencies: [core_dep], install: get_option('daemon').allowed())
executable('sentinel-permit-tool', 'src/permit_tool.cpp', dependencies: [core_dep])
executable('sentinel-approvals-tool', 'src/approvals_tool.cpp', dependencies: [core_dep])
executable('sentinel-witness-send', 'src/witness_tool.cpp', dependencies: [core_dep])
executable('sentinel-cper-summary', 'src/summary_tool.cpp', dependencies: [core_dep])

if get_option('tests').allowed()
    gtest_dep = dependency('gtest', main: true)
    test(
        'coordinator',
        executable(
            'coordinator-tests',
            'test/ledger_test.cpp',
            'test/rules_test.cpp',
            'test/coordinator_test.cpp',
            'test/summary_test.cpp',
            'test/attestation_test.cpp',
            'test/facility_test.cpp',
            'test/blindwindow_test.cpp',
            'test/update_test.cpp',
            'test/release_test.cpp',
            'test/permit_test.cpp',
            'test/approvals_test.cpp',
            'test/witness_test.cpp',
            'test/keystore_test.cpp',
            dependencies: [core_dep, gtest_dep],
            cpp_args: [
                '-DSENTINEL_RULES_JSON="' + meson.current_source_dir() / 'rules/rules.json' + '"',
                '-DSENTINEL_FIXTURES="' + meson.current_source_dir() / 'test/fixtures' + '"',
            ],
        ),
    )
endif
