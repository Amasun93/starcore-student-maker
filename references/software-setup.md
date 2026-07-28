# 课堂软件安装

本页用于 Windows 10/11 64位学生电脑。版本信息核对日期：2026-07-28。官方页面可能更新，离线课堂优先使用老师预先审核的安装包。

## 软件清单与官方来源

| 软件 | 课堂基线 | 官方入口 | Windows安装包/发布源 | 可信签名发布者 |
|---|---|---|---|---|
| DFRobot Mind+ | V2.0.6，Win10/11 64位 | https://mindplus.cc/download.html | https://resource.mindplus.top/mindplus/releases/MindPlus_Setup_2.0.6-md5.58d7.exe | `Zhiwei Robotics Corp.` |
| 雷宇 LaserMaker | 64位稳定版；官方清单标注 v2.1.7.2，包名为 V2.1.7 | https://www.lasermaker.com.cn/ | https://cdn.lasermaker.com.cn/software/education64/stable/install/LaserMaker_V2.1.7_64_Setup.zip | `东莞市雷宇激光设备有限公司` |
| OpenSCAD | 2021.01，Windows 64位稳定版 | https://openscad.org/downloads.html | https://github.com/openscad/openscad/releases/tag/openscad-2021.01 | 官方 EXE 无数字签名，只接受下方固定 SHA-256 |
| Bambu Studio | v2.7.1.62 | https://bambulab.com/zh-cn/download/studio | https://github.com/bambulab/BambuStudio/releases/tag/v02.07.01.62 | `Shanghai Lunkuo Technology Co., Ltd` |

LaserMaker V2.1.7.2 Windows 安装 EXE 的课堂校验值：

```text
SHA-256: 317864C03E2055B5D1224D8C132D811B47FACAFC625A5B3D7CB5BA3E03D847F4
```

OpenSCAD 2021.01 Windows 64位官方安装包：

```text
https://github.com/openscad/openscad/releases/download/openscad-2021.01/OpenSCAD-2021.01-x86-64-Installer.exe
SHA-256: FBE1E590E1AF2AF863F5D92BD263EB4644D0EE29352E3AB566366E87A8F6ED12
```

OpenSCAD 该稳定版安装包没有 Authenticode 数字签名。因此只允许使用上述精确版本、文件名和 SHA-256；任何其他未签名 OpenSCAD EXE 都必须停止并由老师重新核对。不要把“无签名但哈希正确”的例外扩展到其他软件。

Bambu Studio Windows EXE：

```text
https://github.com/bambulab/BambuStudio/releases/download/v02.07.01.62/Bambu_Studio_win-v02.07.01.62-20260616174358.exe
SHA-256: 699FDA3727E8451B763FA00F37E3F8F5970D6D60F6E49E5F9A9A03170375E406
```

不要使用软件下载站、网盘转存或聊天群里的未知安装包。若官网版本已经更新，优先使用官网入口，并重新记录版本、签名和哈希；不要把旧哈希套到新版本。

## 安装流程

### 1. 检查电脑

- 确认 Windows 10/11、64位系统、至少10 GB剩余空间。
- 先运行 `scripts/classroom_software.ps1 -Action check`。没有脚本权限时，在“设置→应用→已安装的应用”中人工检查。
- 已达到课堂基线且能启动的软件不要重复安装。

### 2. 取得安装包

优先顺序：

1. 老师明确提供的 NAS/局域网课堂软件目录。
2. 上表的官方入口。
3. 官方 GitHub 发布页，仅用于 OpenSCAD 和 Bambu Studio。

Skill 不自带安装包，也不自行猜测 NAS 地址。老师没有提供路径时，先询问一次；不回答再使用官网。

LaserMaker 下载的是 ZIP：先正常解压到独立文件夹，再对其中的安装 EXE 执行签名验证。不要直接从压缩包内双击运行。

### 3. 验证安装包

有本机脚本能力时运行：

```powershell
powershell -NoProfile -File scripts/classroom_software.ps1 `
  -Action verify -Product mindplus -InstallerPath "安装包完整路径"
```

将 `mindplus` 替换为 `lasermaker`、`openscad` 或 `bambu-studio`。只有返回 `trusted: true` 才能继续。脚本会对 LaserMaker V2.1.7.2、OpenSCAD 2021.01 和 Bambu Studio v2.7.1.62 强制比较课堂基线 SHA-256；哈希不一致时会拒绝启动。

签名无效、发布者不匹配或文件扩展名不是 EXE/MSI时停止，请老师重新提供安装包。OpenSCAD 2021.01 是唯一无签名例外，并且必须精确匹配固定 SHA-256。不要为了继续而关闭安全检查。

### 4. 获取确认并启动

先向学生展示：软件名、版本、来源、数字签名发布者、安装包路径、是否可能出现UAC。学生明确回复“确认安装 Mind+ / LaserMaker / Bambu Studio”后，才运行：

```powershell
powershell -NoProfile -File scripts/classroom_software.ps1 `
  -Action launch -Product mindplus -InstallerPath "安装包完整路径" `
  -ConfirmInstall "确认安装 Mind+"
```

另外三款确认短语必须分别精确写成 `确认安装 LaserMaker`、`确认安装 OpenSCAD` 和 `确认安装 Bambu Studio`。不要由 AI 自行补写确认短语；必须来自学生当前对话中的明确回复。

脚本只打开正常的可视安装界面，不传入静默安装参数。学生看不懂UAC或安装选项时暂停并叫老师；不得代输管理员账号密码。

若学校策略禁止运行PowerShell脚本，停止使用脚本并改为人工检查；不要使用 `ExecutionPolicy Bypass` 或修改学校安全策略。

### 5. 安装后验证

重新执行 `-Action check`，然后逐项测试：

- Mind+：版本为2.0.6或老师批准版本；能进入上传模式并添加“掌控板”。此时不连接串口、不上传。
- LaserMaker：能新建空白画布、导入一个DXF，并能打开LCPX副本。不要覆盖老师的原始图库。
- OpenSCAD：能打开 Skill 生成的 `enclosure.scad`，按 F5 预览、按 F6 渲染，并将指定部件导出为 STL；不要覆盖学生原始 SCAD。
- Bambu Studio：能启动并选择X1C、0.4mm喷嘴、Generic PETG、0.20mm Standard；不登录也可完成本地模型检查，不发送打印任务。

## 常见问题

| 现象 | 处理 |
|---|---|
| 没有管理员权限 | 停止，让老师接管；不要尝试绕过UAC |
| 签名无效/未知发布者 | 删除本次下载计划，重新从官方或老师离线目录取得 |
| Mind+装好但没有掌控板 | 检查是否为课堂批准版本、扩展是否完成下载、网络/防火墙是否阻断 |
| LaserMaker打开LCPX报版本错误 | 使用老师统一版本；保留原文件，先复制再转换 |
| Bambu Studio首次启动要求选择打印机 | 选择X1C和0.4mm喷嘴；跳过不必要的账号登录 |
| 安装程序启动但不确定是否完成 | 不猜测；等待退出后重新执行check并实际启动软件 |
