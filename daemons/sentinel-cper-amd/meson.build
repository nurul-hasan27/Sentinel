project(
    'sentinel-cper-amd',
    'cpp',
    version: '0.1',
    meson_version: '>=1.2.0',
    default_options: ['cpp_std=c++23', 'warning_level=3', 'werror=true'],
)

json_dep = dependency('nlohmann_json', include_type: 'system')

decode = static_library('amd-cper-decode', 'src/amd_decode.cpp', dependencies: [json_dep], include_directories: include_directories('src'))
decode_dep = declare_dependency(link_with: decode, include_directories: include_directories('src'), dependencies: [json_dep])

executable('sentinel-amd-decode', 'src/decode_tool.cpp', dependencies: [decode_dep], install: get_option('plugin').allowed())

# The phosphor-logging plugin (a shared library loaded by the CPER processor) builds only on the BMC.
if get_option('plugin').allowed()
    pl_dep = dependency('phosphor-logging')
    shared_module(
        'sentinel-amd-cper',
        'src/plugin.cpp',
        dependencies: [decode_dep, pl_dep],
        install: true,
        install_dir: get_option('libdir') / 'phosphor-logging' / 'cper-decoders',
        name_prefix: '',
    )
endif

if get_option('tests').allowed()
    gtest_dep = dependency('gtest', main: true)
    test('unit', executable('unit-tests', 'test/amd_decode_test.cpp', dependencies: [decode_dep, gtest_dep]))
endif
