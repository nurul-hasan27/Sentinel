sensors_lib = static_library('sentinel-power-sensors-core', files('src/sensors.cpp'), include_directories: include_directories('src'))
sensors_dep = declare_dependency(link_with: sensors_lib, include_directories: include_directories('src'))

if get_option('tests').allowed()
    gtest_dep_ps = dependency('gtest', main: true)
    test('power-sensors', executable('power-sensors-tests', 'test/sensors_test.cpp', dependencies: [sensors_dep, gtest_dep_ps]))
endif

if get_option('daemon').allowed()
    sdbus_dep_ps = dependency('sdbusplus')
    boost_dep_ps = dependency('boost')
    executable('sentinel-power-sensors', 'src/main.cpp', dependencies: [sensors_dep, core_dep, sdbus_dep_ps, boost_dep_ps], install: true)
    install_data('systemd/sentinel-power-sensors.service', install_dir: dependency('systemd').get_variable('systemd_system_unit_dir'))
    install_data('dbus/xyz.openbmc_project.Sentinel.PowerSensors.conf', install_dir: get_option('datadir') / 'dbus-1' / 'system.d')
endif
