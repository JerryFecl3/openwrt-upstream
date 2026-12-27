"""Build from a versioned source bundle. Only the release job has a signing key."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tomllib

sys.path.insert(0, str(Path("tools").resolve()))
from sdk import LINE, RELEASE, compile_packages, expected, fetch, matrix, metadata, require, sha
from release import secret, verify

BASE = Path("packages/rtp2httpd")
PKG = tomllib.loads((BASE / "upstream.toml").read_text())
VERSION = PKG["version"]
REV = PKG["revision"]
TAG = f"rtp2httpd/v{VERSION}-r{REV}"
OUT = Path("out")
WORK = Path("work")
BUNDLE = OUT / "source.tar.gz"
REPO = "JerryFecl3/openwrt-upstream"


def run(*args):
    subprocess.run(args, check=True)


def download(url, path, digest):
    if not path.exists():
        run("curl", "-fsSL", "--retry", "4", "--max-time", "180", url, "-o", path)
    require(sha(path) == digest, f"bad source digest: {path}")


def bundle():
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    run("git", "archive", "HEAD", "-o", WORK / "recipes.tar")
    download(f"https://codeload.github.com/{PKG['repo']}/tar.gz/v{VERSION}",
             WORK / "upstream.tar.gz", PKG["source_sha256"])
    download("https://codeload.github.com/openwrt/luci/tar.gz/" + PKG["luci_commit"],
             WORK / "luci.tar.gz", PKG["luci_sha256"])
    with tarfile.open(WORK / "upstream.tar.gz") as src:
        for name in ("LICENSE", "AUTHORS"):
            require(src.extractfile(f"rtp2httpd-{VERSION}/{name}").read() ==
                    (BASE / name).read_bytes(), f"review upstream {name}")
    with tarfile.open(BUNDLE, "w:gz", compresslevel=1) as archive:
        for name in ("recipes.tar", "upstream.tar.gz", "luci.tar.gz"):
            archive.add(WORK / name, "source/" + name)
        for name in ("sdk.py", "release.py", "feed.toml", f"sdk-{RELEASE}.json", "LICENSE"):
            archive.add(Path("tools") / name, "source/tools/" + name)
        archive.add("README.md", "source/README.md")
        for spec, digest in json.loads((BASE / "web-deps.json").read_text()).items():
            pkg, version = spec.rsplit("@", 1)
            name = pkg.split("/")[-1] + "-" + version + ".tgz"
            download(f"https://registry.npmjs.org/{pkg}/-/{name}", WORK / name, digest)
            archive.add(WORK / name, "source/web-deps/" + name)


def prepare(arch):
    WORK.mkdir(exist_ok=True)
    recipes = {"native": {}, "noarch": {}}
    for kind, name, mk in [("native", "rtp2httpd", "core.mk"),
                           ("noarch", "luci-app-rtp2httpd", "ui.mk"),
                           ("noarch", "luci-i18n-rtp2httpd-zh-cn", "zh.mk")]:
        if kind == "noarch" and arch != "x86_64":
            continue
        recipes[kind][name] = name
        folder = WORK / name
        folder.mkdir()
        text = (BASE / mk).read_text().replace("include ../version.mk",
                                               f"PKG_VERSION:={VERSION}\nPKG_RELEASE:={REV}")
        (folder / "Makefile").write_text(text)
    core = WORK / "rtp2httpd"
    shutil.copy(BASE / "THIRD_PARTY_NOTICES", core)
    # Keep upstream Makefiles outside SDK package discovery.
    src = WORK / "source"
    src.mkdir()
    require(sha(Path("upstream.tar.gz")) == PKG["source_sha256"], "wrong source")
    run("tar", "-xf", "upstream.tar.gz", "--strip-components=1", "-C", src)
    if arch == "x86_64":
        require(sha(Path("luci.tar.gz")) == PKG["luci_sha256"], "wrong LuCI")
        run("tar", "-xf", "luci.tar.gz", "-C", WORK,
            "luci-" + PKG["luci_commit"] + "/modules/luci-base/src")
        tool = WORK / ("luci-" + PKG["luci_commit"]) / "modules/luci-base/src"
        run("make", "-C", tool, "po2lmo")
        ui = src / "openwrt-support/luci-app-rtp2httpd"
        run(tool / "po2lmo", ui / "po/zh_Hans/rtp2httpd.po",
            WORK / "luci-i18n-rtp2httpd-zh-cn/rtp2httpd.zh-cn.lmo")
    return recipes


def sign(key):
    apk = Path("sdk/staging_dir/host/bin/apk")
    public = Path("keys/upstream.pem")
    files = {}
    todo = expected(PKG)
    for path in sorted(OUT.glob("*.apk")):
        info = metadata(apk, path)
        name, arch = info["name"], info["arch"]
        todo.remove((name, arch))
        require(info["version"] == f"{VERSION}-r{REV}" and
                path.name == f"{name}-{VERSION}-r{REV}_{arch}.apk", "package mismatch")
        run(apk, "--allow-untrusted", "adbsign", "--sign-key", key, path)
        verify(apk, public, path)
        files[path.name] = sha(path)
    require(not todo, f"missing packages: {todo}")
    manifest = OUT / "manifest.json"
    data = dict(repo=REPO, tag=TAG, line=LINE, files=files, source_sha256=sha(BUNDLE))
    manifest.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    sig = OUT / "manifest.sig"
    run("openssl", "dgst", "-sha256", "-sign", key, "-out", sig, manifest)
    run("openssl", "dgst", "-sha256", "-verify", public, "-signature", sig, manifest)


if __name__ == "__main__":
    command, *args = sys.argv[1:]
    if command == "bundle":
        bundle()
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print("arches=" + json.dumps(matrix(PKG)), file=output)
            print("tag=" + TAG, file=output)
    elif command == "build":
        arch, = args
        item = prepare(arch)
        fetch(arch, Path("sdk"))
        compile_packages(item, arch, WORK, Path("sdk"), OUT)
    elif command == "sign":
        require(os.environ["GITHUB_REPOSITORY"] == REPO, "wrong signing repository")
        with secret() as private:
            sign(private)
    else:
        raise SystemExit("expected bundle, build ARCH or sign")
