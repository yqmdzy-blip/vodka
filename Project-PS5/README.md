# Project PS5

**基于 [VODKA](https://github.com/skuza-oss/vodka) 的 Windows 游戏启动器**，使用 Python、PyQt6 和 Qt Quick 构建。通过全屏界面管理 VODKA 设置、启动游戏，在游戏结束后返回主界面。也支持本机 Steam 游戏和自定义 EXE。

An independent Windows launcher powered by [VODKA](https://github.com/skuza-oss/vodka) by **skuza**. This project uses a separately installed backend through its CLI. It does not contain VODKA, Sony firmware, game files or credentials.

## 与 VODKA 的关系

感谢 **skuza 和 VODKA 贡献者**提供运行后端。Project PS5 是独立的前端项目，使用 VODKA 的配置文件和 run、prepare-shaders 接口。后端的渲染、游戏兼容性与性能取决于 VODKA 版本和硬件。请从[上游发行页](https://github.com/skuza-oss/vodka/releases)获取后端及对应说明。

本项目与 Sony、PlayStation、Rockstar Games、Valve 或 VODKA 团队无官方关联，不模拟 PS5 固件，不提供 PSN 服务。请只使用自己有权使用的游戏和素材。

## 主要功能

- 全屏启动、用户选择、动态背景、焦点动画、控制中心及截图。
- 键鼠和手柄导航，支持 Xbox 按键提示。手柄功能依赖本机驱动和 SDL3。
- 读取本机 Steam 库和自定义程序，跟踪游戏窗口并在退出后返回。
- VODKA 画质设置、HDR、性能提醒、着色器预编译、保存前备份及配置冲突检查。
- 12 种界面语言。部分提示仍可能显示中文或来自后端的原文。

## 下载与安装

[Windows x64 安装包、便携 ZIP 和源码](https://github.com/yqmdzy-blip/Project-PS5/releases/latest) · [安装说明](INSTALL.md) · [VODKA Fork 的 project-ps5 分支](https://github.com/yqmdzy-blip/vodka/tree/project-ps5/Project-PS5)

0.7.3 增加设置 → VODKA → 检查更新。通过上游正式发布页检查版本，需要确认才安装。若使用 F10 汉化等定制后端，安装官方版会替换定制引擎。可在 VODKA 目录创建 .custom-build 文件以启用额外提示。

## 构建与运行

使用 Windows 10/11 x64 和 Python 3.10 x64。需要一个已配置好的 VODKA 安装目录，即使只浏览主界面也会读取其配置。当前对接版本为 [v0.7.6](https://github.com/skuza-oss/vodka/releases/tag/v0.7.6)。

1. 在 VODKA 自带启动器里配置游戏、数据和缓存路径，保存设置。确认安装目录内有 launcher-config.json、vodka.exe 和 SDL3.dll。
2. 在 PowerShell 中执行以下命令。把示例中的 D:\Games\Vodka 换成本机的 VODKA 安装目录。

~~~powershell
git clone https://github.com/yqmdzy-blip/Project-PS5.git
Set-Location Project-PS5
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PROJECT_VODKA = 'D:\Games\Vodka'
.\build.ps1
.\output\ProjectPS5\ProjectPS5.exe
~~~

PROJECT_VODKA 在上面的示例中仅对当前 PowerShell 会话生效。未设置时，首次正常启动会提示选择 VODKA 目录。请将整个 output\ProjectPS5 文件夹一起保留。重新构建会重建该目录，**请先备份 UserData，或把构建结果复制到独立目录使用**。

开发模式可通过以下命令运行。测试使用临时配置及模拟的 Steam 状态，无需启动游戏。

~~~powershell
.\build.ps1 -AssetsOnly
python -m unittest discover -s tools -p "*_tests.py"
python src/main.py
~~~

## 操作

| 操作 | 键盘 |
| --- | --- |
| 导航 / 确认 / 返回 | 方向键 / Enter / Esc |
| 控制中心 / 主页 | Tab / Home |
| 设置 / 截图 | F1 / F12 |
| 切换栏目 | Q / E |
| 电源菜单 | P |

设置 → VODKA → 屏幕和视频包含 HDR 和性能提醒。选择保存会修改本机 VODKA 配置。请先退出游戏及原版启动器。备份位于 UserData/backups。

## 隐私和发布范围

默认使用本地用户。可选的 Google 登录需要自行创建桌面 OAuth 客户端，将下载的 JSON 保存在 UserData/google-client.json。只在主动登录时使用 Google 服务。请勿提交客户端配置、头像、账号资料、截图、日志或存档。开发模式的 UserData 位于 resources 下，打包版位于 EXE 旁。

公开版不包含私人游戏介绍、封面、第三方字体、后端修改版或授权解锁选项。音效、图标和粒子贴图由 tools 中的脚本生成。游戏封面可由本机 Steam 缓存加载。请勿在问题报告中上传未经脱敏的配置或日志。

## 许可

本仓库的启动器源码采用 [GNU GPL v3.0 only](LICENSE)。VODKA、PyQt6、Qt、SDL3、PyInstaller 等独立项目保留各自的许可证。仓库发布源码，若重新分发编译程序，请检查依赖的许可、声明和对应源码要求。
