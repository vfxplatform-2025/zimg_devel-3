# -*- coding: utf-8 -*-
import os
import sys
import shutil
import subprocess

def run_cmd(cmd, cwd=None, env=None):
    print(f"[RUN] {cmd}")
    subprocess.run(cmd, cwd=cwd, env=env, shell=True, check=True)

def clean_build_dir(build_path):
    if os.path.exists(build_path):
        print(f"🧹 Cleaning build directory (excluding build.rxt): {build_path}")
        for item in os.listdir(build_path):
            p = os.path.join(build_path, item)
            if os.path.isfile(p) and item.endswith(".rxt"):
                print(f"🔒 Preserving {item}")
                continue
            if os.path.isdir(p):
                shutil.rmtree(p)
            elif os.path.exists(p):
                os.remove(p)
    else:
        os.makedirs(build_path, exist_ok=True)
        print(f"📁 Created build directory: {build_path}")

def clean_install_dir(install_path):
    if os.path.exists(install_path):
        print(f"🧹 Removing install directory: {install_path}")
        shutil.rmtree(install_path)

def ensure_source(version, source_path):
    src_dir = os.path.join(source_path, "source", f"zimg-{version}")
    if not os.path.exists(src_dir):
        print("🔁 Source missing. Running get_source.sh...")
        get_source_script = os.path.join(source_path, "get_source.sh")
        if not os.path.exists(get_source_script):
            raise FileNotFoundError(f"get_source.sh not found: {get_source_script}")
        run_cmd(f"bash {get_source_script}", cwd=source_path)
    if not os.path.exists(src_dir):
        raise FileNotFoundError(f"Source directory still missing: {src_dir}")
    print(f"✅ Source present: {src_dir}")
    return src_dir

def copy_package_py(source_path, install_path):
    src_pkg = os.path.join(source_path, "package.py")
    dst_pkg = os.path.join(install_path, "package.py")
    if os.path.exists(src_pkg):
        print(f"📄 Copying package.py → {dst_pkg}")
        shutil.copy(src_pkg, dst_pkg)

def build(source_path, build_path, install_path, targets):
    version = os.environ.get("REZ_BUILD_PROJECT_VERSION", "3.0.6")
    src_dir = ensure_source(version, source_path)

    # 클린업
    clean_build_dir(build_path)
    if "install" in targets:
        install_path = f"/core/Linux/APPZ/packages/zimg_devel/{version}"
        clean_install_dir(install_path)

    # 공통 최적화 플래그
    env = os.environ.copy()
    env["CFLAGS"]   = (env.get("CFLAGS", "")   + " -O3 -fPIC").strip()
    env["CXXFLAGS"] = (env.get("CXXFLAGS", "") + " -O3 -fPIC").strip()

    # 빌드 시스템 감지 및 configure 생성
    has_configure   = os.path.exists(os.path.join(src_dir, "configure"))
    has_configure_ac = os.path.exists(os.path.join(src_dir, "configure.ac")) or os.path.exists(os.path.join(src_dir, "configure.in"))
    has_cmakelists  = os.path.exists(os.path.join(src_dir, "CMakeLists.txt"))
    has_mesonbuild  = os.path.exists(os.path.join(src_dir, "meson.build"))

    # configure가 없지만 configure.ac가 있으면 autogen 실행
    if not has_configure and has_configure_ac:
        print("🔧 Running autogen to generate configure script...")
        
        # autogen.sh가 있으면 실행
        autogen_script = os.path.join(src_dir, "autogen.sh")
        if os.path.exists(autogen_script):
            run_cmd("bash autogen.sh", cwd=src_dir, env=env)
        else:
            # 수동으로 autoreconf 실행
            run_cmd("autoreconf -fiv", cwd=src_dir, env=env)
        
        has_configure = os.path.exists(os.path.join(src_dir, "configure"))

    if has_configure:
        # ===== Autotools =====
        os.makedirs(build_path, exist_ok=True)
        run_cmd(f"{src_dir}/configure --prefix={install_path} --enable-shared --disable-static", cwd=build_path, env=env)
        run_cmd("make -j$(nproc)", cwd=build_path, env=env)
        if "install" in targets:
            run_cmd("make install", cwd=build_path, env=env)

    elif has_cmakelists:
        # ===== CMake + Ninja =====
        os.makedirs(build_path, exist_ok=True)
        cmake_cfg = [
            "cmake",
            f"-S {src_dir}",
            f"-B {build_path}",
            f"-DCMAKE_INSTALL_PREFIX={install_path}",
            "-DCMAKE_BUILD_TYPE=Release",
            "-DBUILD_SHARED_LIBS=ON",
            "-GNinja"
        ]
        run_cmd(" ".join(cmake_cfg), env=env)
        run_cmd("ninja -v", cwd=build_path, env=env)
        if "install" in targets:
            run_cmd("ninja install", cwd=build_path, env=env)

    elif has_mesonbuild:
        # ===== Meson =====
        os.makedirs(build_path, exist_ok=True)
        meson_setup = [
            "meson", "setup", build_path, src_dir,
            f"--prefix={install_path}",
            "--buildtype=release",
            "-Ddefault_library=shared"
        ]
        run_cmd(" ".join(meson_setup), cwd=source_path, env=env)
        run_cmd("ninja -v", cwd=build_path, env=env)
        if "install" in targets:
            run_cmd("ninja install", cwd=build_path, env=env)

    else:
        # 디버깅 정보 출력
        print(f"🔍 Debug: Checking {src_dir}")
        print(f"  - configure: {has_configure}")
        print(f"  - configure.ac: {has_configure_ac}")
        print(f"  - CMakeLists.txt: {has_cmakelists}")
        print(f"  - meson.build: {has_mesonbuild}")
        
        # 디렉토리 내용 출력
        print("📁 Directory contents:")
        for item in os.listdir(src_dir):
            print(f"  - {item}")
            
        raise RuntimeError("No known build system found in zimg source (configure/CMakeLists.txt/meson.build).")

    if "install" in targets:
        copy_package_py(source_path, install_path)

    print("✅ zimg_devel build complete.")

if __name__ == "__main__":
    build(
        source_path=os.environ["REZ_BUILD_SOURCE_PATH"],
        build_path=os.environ["REZ_BUILD_PATH"],
        install_path=os.environ["REZ_BUILD_INSTALL_PATH"],
        targets=sys.argv[1:]
    )
