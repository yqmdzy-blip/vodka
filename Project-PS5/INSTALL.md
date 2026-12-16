# Project PS5 0.7.3 安装说明

基于 [VODKA](https://github.com/skuza-oss/vodka) 的独立启动器，需 Windows 10/11 x64。请先在 VODKA 原版启动器中设置游戏、缓存和数据路径，并确认能正常进入游戏。验证版本为 0.7.6。安装包不含后端、游戏、存档、模组或登录凭据。

## 选择下载文件

到 [Releases](https://github.com/yqmdzy-blip/Project-PS5/releases/latest) 展开 Assets。Windows 用户任选安装版或便携版，无需 Python。

- **ProjectPS5-0.7.3-Windows-x64-Setup.exe** 安装程序。运行后选一个可写的空文件夹，点击安装。
- **ProjectPS5-0.7.3-Windows-x64-Portable.zip** 便携版。完整解压，保持 EXE、_internal、Assets 和 QML 文件的相对位置。不要直接在压缩包里打开。
- **ProjectPS5-0.7.3-Source.zip** 开发用源码，构建步骤见 README.md。GitHub 自动生成的 Source code 也属于源码。
- **SHA256SUMS.txt** 文件校验值。可在 PowerShell 运行 Get-FileHash .\ProjectPS5-0.7.3-Windows-x64-Setup.exe 对照。此版本没有 Windows 代码签名。如来源或校验值异常请停止安装。

## 首次启动

1. 双击安装目录中的 ProjectPS5.exe。
2. 选择包含 vodka.exe、launcher-config.json 的 VODKA 安装文件夹。请勿选择游戏目录。已设置 PROJECT_VODKA 环境变量时，优先使用该路径。
3. 按 Enter 或 Xbox A 进入，方向键移动，Esc 或 B 返回。F1 打开设置，Tab 打开控制中心。
4. 需要换路径时，退出程序并改名 UserData\vodka-path.txt，重新打开后再选择。
5. 如需桌面入口，右击 ProjectPS5.exe，在“显示更多选项”中选择“发送到 → 桌面快捷方式”。

## 更新与回退

设置 → VODKA → 检查更新。只检查上游正式版。请先保存设置并关闭游戏和原版启动器，再确认安装。下载校验完毕后会备份到 VODKA\backup\before-版本-时间戳。安装期间不要运行另一个启动器。

官方更新会替换自定义引擎，包括定制的中文 F10 菜单。需要保留汉化时请取消。此功能不会更新 Project PS5 本身。更新启动器时请退出旧版，备份整个 UserData 并将其复制到新版空白安装目录。不要覆盖 VODKA 目录。

如需回退 VODKA，请先退出程序并保留当前文件副本，再从对应备份恢复程序文件。new-files.json 记录新增文件。配置、存档、模组和缓存无需回退。网络检查失败时可查看 UserData\update.log，请勿公开个人路径或登录信息。
