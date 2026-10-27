exporter_lib = static_library(
    'sentinel-exporter-core',
    files('src/metrics.cpp'),
    dependencies: [core_dep],
    include_directories: include_directories('src'),
)
exporter_dep = declare_dependency(link_with: exporter_lib, include_directories: include_directories('src'), dependencies: [core_dep])

# no D-Bus needed: the exporter builds and runs on any machine
executable('sentinel-exporter', 'src/main.cpp', dependencies: [exporter_dep], install: get_option('daemon').allowed())
if get_option('daemon').allowed()
    install_data('systemd/sentinel-exporter.service', install_dir: dependency('systemd').get_variable('systemd_system_unit_dir'))
endif

if get_option('tests').allowed()
    gtest_dep_exp = dependency('gtest', main: true)
    test('exporter', executable('exporter-tests', 'test/metrics_test.cpp', dependencies: [exporter_dep, gtest_dep_exp]))
endif
