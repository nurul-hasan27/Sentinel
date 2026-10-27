peer_src = files('src/peer.cpp', 'src/http_server.cpp')
peer_lib = static_library(
    'sentinel-peer-core',
    peer_src,
    dependencies: [core_dep],
    include_directories: include_directories('src'),
)
peer_dep = declare_dependency(link_with: peer_lib, include_directories: include_directories('src'), dependencies: [core_dep])

if get_option('tests').allowed()
    gtest_dep_peer = dependency('gtest', main: true)
    test('peer', executable('peer-tests', 'test/peer_test.cpp', dependencies: [peer_dep, gtest_dep_peer]))
endif

if get_option('daemon').allowed()
    sdbus_dep_peer = dependency('sdbusplus')
    boost_dep_peer = dependency('boost')
    executable('sentinel-peer', 'src/main.cpp', dependencies: [peer_dep, sdbus_dep_peer, boost_dep_peer], install: true)
    install_data('systemd/sentinel-peer.service', install_dir: dependency('systemd').get_variable('systemd_system_unit_dir'))
    install_data('dbus/xyz.openbmc_project.Sentinel.Peer.conf', install_dir: get_option('datadir') / 'dbus-1' / 'system.d')
endif
