project(
    'sentinel-daemons',
    'cpp',
    version: '0.1',
    meson_version: '>=1.2.0',
    default_options: ['cpp_std=c++23', 'warning_level=3', 'werror=true'],
)

json_dep = dependency('nlohmann_json', include_type: 'system')

# Order matters: the coordinator uses the AMD decoder library defined first.
subdir('sentinel-cper-amd')
subdir('sentinel-coordinator')
subdir('sentinel-peer')
subdir('sentinel-exporter')
subdir('sentinel-power-sensors')
