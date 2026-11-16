# 阿里云 PPU 状态监控

访问 [16 卡 PPU 状态页](https://www.ai-cbdes-rule.com/gaasd/status-ppu)。页面、静态资源和三个 API 均要求 HTTPS Basic 认证，使用与腾讯云 GAASD 状态页相同的管理员账号。若以后更换腾讯云密码，需要同步更新阿里云的校验文件并重启网页任务。

## 已验证的配置

2026-11-16 20:30（北京时间）核验时，采集和网页任务均在运行，最近一次成功采样距检查时间 16 秒。实时负载和历史曲线请在状态页查看。

| 项目 | 核验结果 |
| --- | --- |
| 计算节点 | `qcjd-ppu-02`，Alibaba Cloud Linux 3，256 个逻辑 CPU |
| 加速卡 | 16 张 PPU-ZW810E，每张 96 GiB，总显存 1,536 GiB |
| 驱动 | `1.5.1-1d747a` |
| SSH 访问 | LG 本机与阿里云 Windows 的公钥均已在内网跳板和计算节点验证 |
| 开机恢复 | 两项 Windows 任务已配置开机启动。云机重启后 VPN 能否自动恢复认证仍待实测 |

## 采集与存储

Windows 任务计划程序的 `GAASD-PPU-Collector` 每 30 秒经奇安信 VPN、`172.30.61.195:22224` 和 SSH 读取 `qcjd-ppu-02`。计算节点运行 `/usr/bin/python3.11 /opt/gaasd-ppu-monitor/probe.py`，使用独立目录内的 psutil 和驱动附带的 PPU-SMI。采集只查询主机、进程名和设备计数器。探针使用约一秒的差分窗口测量 CPU、网络与磁盘速率。

管理员 SSH 身份运行采集任务，网页任务 `GAASD-PPU-Web` 使用 Windows Local Service。两项任务均配置为系统启动时运行。奇安信 VPN 会话须保持连接。采集失败时保留最后一次成功数据，前端会显示连接异常或过期提示。

状态文件位于 `C:\ProgramData\GAASD-PPU-Monitor\data`。最近 24 小时趋势按分钟汇总，SQLite 为 16 卡完整采样保留 400 天，支持北京时间自然日和周一至周日查询。没有完整采样的时段显示为空缺。

## 发布结构

| 位置 | 用途 |
| --- | --- |
| `C:\ProgramData\GAASD-PPU-Monitor\app` | 采集、网页应用、共享界面资源及 Python 依赖 |
| `C:\ProgramData\GAASD-PPU-Monitor\runtime` | 独立的 Windows Python 运行目录 |
| `C:\ProgramData\GAASD-PPU-Monitor\auth\verifier.json` | 用户名和与腾讯云相同的加盐 scrypt 校验值 |
| `C:\ProgramData\GAASD-PPU-Monitor\private` | 采集专用 SSH 客户端配置、部署包、发布脚本和 Caddyfile 备份 |
| `C:\srv\ai-cbdes-rule\app\.runtime\Caddyfile` | 精确匹配状态页及子路径，反向代理到 `127.0.0.1:18465` |

`build.py STAGE` 读取仓库中的共享状态页、采集和统计源码，在指定目录生成 `linux` 和 `windows` 两组文件。准备 `STAGE/wheels/linux` 下兼容 Python 3.11、x86_64 的 psutil 7.2.2 wheel，以及 `STAGE/wheels/windows` 下兼容 Python 3.13、win_amd64 的 psutil 7.2.2 与 waitress 3.0.2 wheels。Linux 包放在探针目录，Windows 包放在上述 app 目录。两端均无需向系统 Python 安装依赖。

`install-tasks.ps1` 注册两个开机任务，可用 `-Component Collector` 或 `-Component Web` 选择更新其中一个。`publish_route.py` 执行首次路由安装，核对磁盘配置与 Caddy 当前生效配置，备份原文件并校验后热加载。发布后检查状态页认证与原首页内容，失败会恢复配置。

## 运维检查

在阿里云 Windows PowerShell 执行：

```powershell
Get-ScheduledTask -TaskName GAASD-PPU-Collector,GAASD-PPU-Web
Get-Content C:\ProgramData\GAASD-PPU-Monitor\data\connection.json
ssh -o BatchMode=yes -p 22224 root@172.30.61.195 hostname
ssh -o BatchMode=yes -J root@172.30.61.195:22224 root@172.25.17.33 hostname
```

从 LG 本机经阿里云连到计算节点：

```sh
ssh -J Administrator@47.110.142.63,root@172.30.61.195:22224 root@172.25.17.33
```

本机仅需能访问阿里云的 SSH 服务。奇安信 VPN 运行在阿里云 Windows 上，`172.30.61.195:22224` 是 VPN 内的 SSH 跳板，`172.25.17.33:22` 是最终计算节点。从仓库根目录执行以下命令可先检查跳板的 SSH 响应，再核对最终主机名。

```powershell
.\ops\ppu-monitor\Test-AliyunPpuRelay.ps1 -VerifyPPU
```

计算节点应返回 `qcjd-ppu-02`。最近一次快照和北京时间统计可从受认证的 `/gaasd/status-ppu/api/snapshot`、`/api/history` 和 `/api/gpu-usage` 读取，后两个 API 同样位于 `/gaasd/status-ppu` 下。
