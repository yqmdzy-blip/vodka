"""Stable VODKA updates. Only the official runtime, shaders and notices may change."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import zipfile
from urllib.request import Request, urlopen

import psutil

REPO = "skuza-oss/vodka"
WEB = "https://github.com/" + REPO + "/releases"
API = "https://api.github.com/repos/" + REPO + "/releases/latest"
ZIP = "vodka-win64.zip"
LIMIT = 256 * 1024 * 1024
CORE = {"vodka.exe", "vodka-launcher.exe", "CHANGELOG.md", "README.md", "LICENSE"}


def number(version):
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("无法确认版本")
    return tuple(map(int, version.split(".")))


def fetch(url, limit, report=None):
    request = Request(url, headers={"User-Agent": "Project-PS5-Update", "Cache-Control": "no-cache"})
    with urlopen(request, timeout=30) as response:
        if not response.url.startswith("https://"):
            raise ValueError("HTTPS")
        data = bytearray()
        last = 0
        while True:
            block = response.read(128 * 1024)
            if not block:
                return data
            data.extend(block)
            if len(data) > limit:
                raise ValueError("下载大小异常")
            if report and time.monotonic() - last > .25:
                report(f"{len(data)/1048576:.1f} / {limit/1048576:.1f} MiB")
                last = time.monotonic()


def latest():
    release = json.loads(fetch(API, 2 * 1024 * 1024))
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not tag.startswith("v"):
        raise ValueError("非正式版")
    number(tag[1:])
    asset = next((a for a in release["assets"] if a["name"] == ZIP), {})
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", asset.get("digest") or "") or not 0 < asset["size"] <= LIMIT:
        raise ValueError("缺少 SHA-256")
    return tag[1:], asset["digest"][7:], asset["size"]


def download(info, report):
    version, digest, size = info
    number(version)
    base = WEB + "/download/v" + version + "/"
    sums = fetch(base + "SHA256SUMS.txt", 65536).decode("utf-8-sig")
    if not re.search(r"(?m)^" + digest + r"[ \t]+\*?vodka-win64\.zip\r?$", sums):
        raise ValueError("SHA-256 校验失败")
    data = fetch(base + ZIP, size, report)
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("SHA-256 校验失败")
    return data


def localized(root):
    return "HDR 与特效".encode() in (root / "vodka.exe").read_bytes() or (root / ".custom-build").exists()


def idle():
    if any((p.info["name"] or "").lower() in {"vodka.exe","vodka-launcher.exe"}
           for p in psutil.process_iter(["name"])):
        raise RuntimeError("请先退出游戏和原版启动器")


def unpack(archive, stage, version):
    files = set()
    total = 0
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            name = item.filename
            if name not in CORE and not re.fullmatch(
                    r"shader-replace/(?:nvidia-od/)?[0-9a-f]{16}\.(?:compute|pixel|vertex)\.(?:dxil|interface|views|cbvs|srvs|tsrvs|tuavs|uavs)|licenses/[a-zA-Z0-9_-]+\.txt", name):
                continue
            total += item.file_size
            if name in files or total > 2*LIMIT or item.file_size > LIMIT//2 or item.is_dir():
                raise ValueError("更新包异常")
            out = stage / name
            out.parent.mkdir(exist_ok=True,parents=True)
            out.write_bytes(z.read(item))
            files.add(name)
    if not CORE <= files or not any(x.endswith(".dxil") for x in files):
        raise ValueError("更新包不完整")
    if not re.search(r"(?m)^## " + re.escape(version) + r"\b", (stage/"CHANGELOG.md").read_text("utf8")[:200]):
        raise ValueError("版本不匹配")
    ids = []
    for name in ("vodka.exe","vodka-launcher.exe"):
        match = re.search(rb"VODKA-BUILD-ID:([0-9a-f]{12}-\d{14});", (stage/name).read_bytes())
        if not match:
            raise ValueError("Build ID")
        ids.append(match[1])
    if ids[0] != ids[1]:
        raise ValueError("Build ID")
    return sorted(files)


def apply(root, data, info, current, allow_custom=False):
    root = root.resolve()
    version, digest, size = info
    if number(version) <= number(current) or len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("版本或校验值不匹配")
    idle()
    if localized(root) and not allow_custom:
        raise RuntimeError("检测到定制版")
    with tempfile.TemporaryDirectory(dir=root, prefix=".update-") as tmp:
        stage = Path(tmp)
        archive = stage / ZIP
        archive.write_bytes(data)
        files = unpack(archive, stage, version)
        if not re.search(r"(?m)^## \[?v?" + re.escape(current) + r"\b", (root/"CHANGELOG.md").read_text("utf8")[:200]):
            raise RuntimeError("本地版本已改变")
        backup = root / "backup" / ("before-" + version + "-" + str(time.time_ns()))
        backup.mkdir(parents=True)
        new = []
        for name in files + ["launcher-config.json","bindings.ini","data/7952987A/settings.ini"]:
            dest = root / name
            if dest.resolve() != dest:
                raise RuntimeError("不支持链接目录")
            if dest.exists():
                (backup/name).parent.mkdir(exist_ok=True,parents=True)
                shutil.copy2(dest, backup/name)
            elif name in files:
                new.append(name)
        (backup/"new-files.json").write_text(json.dumps(new),"utf8")
        idle()
        changed = []
        try:
            for name in files:
                dest = root/name
                dest.parent.mkdir(exist_ok=True)
                os.replace(stage/name, dest)
                changed.append(name)
            for mode in ("run","prepare-shaders"):
                subprocess.run([str(root/"vodka.exe"),mode,"--help"],cwd=root,timeout=12,
                               creationflags=0x08000000,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        except BaseException:
            failed = []
            for name in reversed(changed):
                try:
                    if name in new:
                        (root/name).unlink()
                    else:
                        shutil.copy2(backup/name, root/name)
                except OSError:
                    failed.append(name)
            if failed:
                raise RuntimeError("回滚不完整，请检查备份 " + str(backup))
            raise RuntimeError("更新失败，已回滚")
        return backup

