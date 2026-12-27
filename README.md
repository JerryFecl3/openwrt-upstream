# openwrt-upstream

为 [openwrt-feed](https://github.com/JerryFecl3/openwrt-feed) 独立打包第三方稳定版。这里维护打包规则，不是上游官方仓库。仅面向 OpenWrt 25.12 的 APK。

[stackia/rtp2httpd](https://github.com/stackia/rtp2httpd) 的应用源码保持原样。核心包按架构构建，LuCI 界面和简体中文包各构建一次。安装核心不要求安装 LuCI。使用上游已生成的 Web 资源，保留两份配置文件及上游启动脚本。首版使用 r2，避免覆盖与上游 r1 同名同版本的不同构建。

## 对应源码与重建

从 [Releases](https://github.com/JerryFecl3/openwrt-upstream/releases) 下载同一版本的 **source.tar.gz**、manifest.json 和 manifest.sig。GitHub 自动生成的源码压缩包仅包含打包仓库。用本仓库可信的 keys/upstream.pem 核验清单，再比对 source_sha256。

在干净的 Ubuntu 24.04 x86_64 环境以普通用户运行，需 Python 3.12、OpenWrt SDK 构建依赖、curl、tar 及 zstd。SDK 会从官方镜像下载并核验，架构名见 tools/sdk-*.json。

```sh
openssl dgst -sha256 -verify keys/upstream.pem -signature manifest.sig manifest.json
python3 -c 'import json; print(json.load(open("manifest.json"))["source_sha256"], " source.tar.gz")' | sha256sum -c -
tar xf source.tar.gz
cd source
tar xf recipes.tar
python3 build.py build x86_64
```

未签名 APK 位于 out/。其他架构请在新目录解压后构建。upstream.tar.gz 包含程序、LuCI、Web 前端及 WASM 源码和构建脚本，web-deps/ 附带前端依赖，luci.tar.gz 提供 po2lmo。recipes.tar 包含本次打包脚本和 Actions 流程，tools/ 来自固定版本的 openwrt-feed。

## 发布与许可

维护者审核新稳定版、许可证及依赖后，更新 packages/rtp2httpd 中的来源、哈希、版本及声明。手动运行 Build rtp2httpd，默认只构建。勾选 publish 才会从 main 在独立任务中签名并发布，标签为 rtp2httpd/v版本-r修订号。私钥仅存于签名环境，终端只信任聚合源公钥。

仓库原创脚本采用 MIT。rtp2httpd 及其 LuCI 组件遵循上游 GNU GPL，详见 [LICENSE](packages/rtp2httpd/LICENSE)、[AUTHORS](packages/rtp2httpd/AUTHORS) 及 [第三方声明](packages/rtp2httpd/THIRD_PARTY_NOTICES)。分发的依赖和工具各自沿用原许可。
