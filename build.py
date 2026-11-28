"""一键打包脚本。

用法(在项目根目录执行):
    python build.py

前置条件:
    pip install -r requirements.txt
    pip install pyinstaller

产物:
    dist_build/桌面精灵V2/        可直接运行的程序目录
    dist_build/桌面精灵_V2.zip    用于上传到 GitHub Release 的压缩包
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
APP_NAME = "桌面精灵V2"
DIST_DIR = os.path.join(ROOT, "dist_build")

# 每次发布新包时改这里,它会写进包内的《使用说明.txt》
VERSION = "2.0.1"

HIDDEN_IMPORTS = [
    "numpy", "tkinter", "psutil", "requests",
    "win32gui", "win32ui", "win32con", "win32api",
]


def clean_previous():
    """删除上一次的打包输出,避免残留文件混进新包。"""
    if os.path.isdir(DIST_DIR):
        print(f"[1/4] 清理旧输出: {DIST_DIR}")
        shutil.rmtree(DIST_DIR)
    else:
        print("[1/4] 无旧输出,跳过清理")


def run_pyinstaller():
    print("[2/4] 开始打包,首次执行约需 1 分钟...")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--onedir", "--noconsole",
        "--name", APP_NAME,
        "--distpath", DIST_DIR,
        "--runtime-hook", os.path.join("build_assets", "rthook_chdir.py"),
    ]
    for mod in HIDDEN_IMPORTS:
        cmd += ["--hidden-import", mod]
    cmd.append("main.py")
    subprocess.run(cmd, cwd=ROOT, check=True)


def copy_assets():
    """把素材与台词复制到 exe 同级目录。"""
    print("[3/4] 复制素材与台词")
    target = os.path.join(DIST_DIR, APP_NAME)

    src_assets = os.path.join(ROOT, "assets")
    dst_assets = os.path.join(target, "assets")
    shutil.copytree(src_assets, dst_assets, dirs_exist_ok=True)

    cache = os.path.join(dst_assets, "__pycache__")
    if os.path.isdir(cache):
        shutil.rmtree(cache)

    shutil.copy2(os.path.join(ROOT, "dialogues.json"), target)

    # 面向普通用户的使用说明,必须随包分发,
    # 否则只拿到 zip 的人不知道 AI 功能要怎么配。
    guide_src = os.path.join(ROOT, "build_assets", "使用说明.txt")
    with open(guide_src, "r", encoding="utf-8-sig") as f:
        guide = f.read().replace("{VERSION}", VERSION)
    with open(os.path.join(target, "使用说明.txt"), "w", encoding="utf-8-sig") as f:
        f.write(guide)
    print(f"       已写入使用说明 (版本 {VERSION})")

    for junk in ("err.log", "api_key.txt"):
        path = os.path.join(target, junk)
        if os.path.exists(path):
            os.remove(path)


def make_zip():
    print("[4/4] 压缩")
    base = os.path.join(DIST_DIR, "桌面精灵_V2")
    shutil.make_archive(base, "zip", root_dir=DIST_DIR, base_dir=APP_NAME)
    print("\n打包完成:")
    print(f"  程序目录: {os.path.join(DIST_DIR, APP_NAME)}")
    print(f"  上传用包: {base}.zip")


if __name__ == "__main__":
    clean_previous()
    run_pyinstaller()
    copy_assets()
    make_zip()
