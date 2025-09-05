# -*- coding: utf-8 -*-

name = "zimg_devel"
version = "3.0.6"
authors = ["sekrit-twc"]
description = "zimg development package (headers + shared libs) for HDR/zscale"

# CMake/Autotools/Meson 어느 쪽이든 빌드 가능하게 도구 포함
build_requires = ["cmake", "ninja",  "python-3.13"]

# rez-build가 rezbuild.py를 실행하도록 지정
build_command = "python {root}/rezbuild.py {install}"

def commands():
    env.LD_LIBRARY_PATH.append("{root}/lib")
    env.PKG_CONFIG_PATH.append("{root}/lib/pkgconfig")
    env.CPATH.append("{root}/include")
    env.CMAKE_PREFIX_PATH.append("{root}")
    env.ZIMG_ROOT = "{root}"

