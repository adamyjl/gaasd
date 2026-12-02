# GAASD 网站：技术实现、代码与维护

GAASD（Graphic AI-Augmented Software Developer）宣传网站及其访问统计、服务器状态后台。当前发布源码位于 `D:\Code\GAASD-Web-Review`（`feature/why-cbdes-review`），原 `D:\Code\GAASD-Web` 的 main 检出保留，线上运行于腾讯云轻量应用服务器 `49.232.60.144`。网站、视频、统计和采集均在服务器运行，本机关机不影响线上服务。

本文按 **2026-10-21 实际源码和服务器配置**整理。统计口径详见 [STATISTICS.md](STATISTICS.md)，服务器状态与 GPU 日 / 周统计详见 [STATUS.md](STATUS.md)，新增六机监控见 [部署与维护记录](docs/fleet-monitor-20261020.md)，全部 SSH 中转入口及端口分配见 [中转总览](docs/ssh-relays.md)，办公室开发机直连隧道及 `/status2` 详见 [运维记录](docs/office-tunnel-20261017.md)，完整备份与恢复详见 [BACKUP.md](BACKUP.md)。

代码备份仓库：[adamyjl/gaasd](https://github.com/adamyjl/gaasd)。**GitHub 仅保存源码、测试、构建/部署脚本、依赖清单和说明文件**，不上传视频、图片、PDF、地区数据库、访问数据、生产凭据或完整备份包。下文的目录结构描述完整本地项目；克隆仓库后须先恢复外部资源才能完整预览、构建和部署。具体步骤及资源校验清单见 [GitHub 代码备份说明](docs/github-backup.md)。

## 1. 入口与当前版本

2026-12-02 已汇总全部 SSH 反向通道及 A100 / PPU 跳板路线，补齐现场工控机、4090 HIL 台架和幻16的安装 profile。请从 [最新端口与连通性总表](docs/ssh-relays.md)、[安装 / 恢复说明和客户端别名](ops/ssh-relays/README.md) 查阅；代码推送不会自动部署或重启现有服务。

当前双语 CBDES 页面已发布至正式域名，见 [2026-09-28 发布记录](docs/production-20260928.md)；方向 01 于 2026-09-29 更新两段视频，见 [方向 01 更新记录](docs/platform-20260929.md)。独立 Pages 预览及维护方式见 [设计评审说明](docs/why-cbdes-review.md)。源码仍在功能分支；正式发布不自动合并 main。

| 地址                                | 内容                                                           | 权限       |
| ----------------------------------- | -------------------------------------------------------------- | ---------- |
| `https://gaasd.com/`                | 默认中文首页、中文封面、中文总览及四个中文模块视频 | 公开       |
| `https://gaasd.com/en/`             | 英文首页、英文封面、英文配音总览及四个英文模块视频 | 公开       |
| `https://gaasd.com/cn/`             | 原中文地址保留，与默认首页相同内容         | 公开       |
| `https://gaasd.com/privacy.html`    | 中文数据用途说明、当前浏览器统计开关                           | 公开       |
| `https://gaasd.com/en/privacy.html` | 英文数据用途说明、共用当前浏览器统计偏好                       | 公开       |
| `https://gaasd.com/statistics`      | 访问、IP 归属地、浏览器、视频播放报表与 CSV                    | 管理员     |
| `https://gaasd.com/status`          | 腾讯云 / 内网切换；CPU、内存、Swap、磁盘、网络、服务、趋势及内网 8 GPU | 同一管理员 |
| `https://gaasd.com/status1`         | 十机总览：3 台 GPU 服务器、5 台开发机器、2 台中转机器，资源汇总与相对腾讯云延迟 | 同一管理员 |
| `https://gaasd.com/status2/`        | 办公室 3060 Ti 开发机现有硬件监控，独立 SSH 隧道直连腾讯云 | 同一管理员 |
| `https://gaasd.com/status3`         | 苏州 Windows 硬件、温度、每核 CPU、GPU、软件资源及网络/磁盘监控 | 同一管理员 |
| `https://gaasd.com/status4`         | 苏州 8×RTX 4090 / 8×RTX 5090 切换、实时指标及独立日/周历史 | 同一管理员 |
| `https://gaasd.com/status5`         | [清华办公室四台 RTX PRO 6000 切换](docs/pro6000-four-20261031.md)：硬件、实时资源、GPU 与独立 24 小时趋势 | 同一管理员 |
| [阿里云 PPU 状态页](https://www.ai-cbdes-rule.com/gaasd/status-ppu) | 16 卡 ZW810E 实时监控、24 小时趋势和按日／周统计。[SSH 入口与运维说明](ops/ppu-monitor/README.md) | 同一管理员 |
| `https://gaasd.com/analysis`        | CPU/GPU 性能与容量图表、每半小时 AI 分析三台 GPU 的任务、历史与费用 | 同一管理员 |
| `https://gaasd.com/healthz`         | Nginx 存活响应                                                 | 公开       |

HTTP 和 `www.gaasd.com` 以 308 跳转至 HTTPS 主域名；`/cn`、`/en` 分别以 301 跳转至 `/cn/`、`/en/`。`http://49.232.60.144/gaasd-test/` 保留兼容预览，正式访问使用域名 HTTPS。主站默认中文，顶部 EN 可切换到 `/en/`；英文文案、封面和对应视频保留，备案号仍为中文。旧 `/cn/` 地址可继续访问，其 canonical 指向主站。

| 项目         | 当前值                                               |
| ------------ | ---------------------------------------------------- |
| SSH          | `ssh ubuntu@49.232.60.144`，使用已有 SSH 密钥        |
| 前端版本     | `/var/www/gaasd-test/releases/20261008T095600`       |
| 前端活动链接 | `/var/www/gaasd-test/public`                         |
| 后端版本     | `/opt/gaasd-analytics/releases/20261021T193200`      |
| 后端活动链接 | `/opt/gaasd-analytics/current`                       |
| Python 环境  | `/opt/gaasd-analytics/venv`，Python 3.12.3           |
| 系统         | Ubuntu 24.04、Nginx、systemd                         |
| 管理员       | 用户名 `gaasd-admin`；密码不写入源码或本文           |
| ICP 页脚     | `京ICP备2026057773号`，链接至工信部备案查询网站      |
| 公安备案页脚 | `京公网安备11010802050298号`，链接至公安备案查询页面 |

前后端版本可以不同：本次上线双语 Why CBDES、当前首屏及缩写说明、桌面 2×2 / 手机 1×4 开发方向、中英文切换，以及方向 02/04 四个新视频。方向 01 视频于 2026-09-29 另行更新；总览、方向 03、封面、备案信息及后端保持原样。实际版本以 `readlink -f` 为准；`/healthz` 中的旧 `release` 字符串不是部署版本号。源码通过 Git 和 GitHub 备份；线上发布继续使用时间戳版本目录和 SHA-256 清单管理，推送 GitHub 不会自动部署。

公安备案链接为 `https://beian.mps.gov.cn/#/query/webSearch?code=11010802050298`，使用新窗口打开及 `noopener noreferrer`。备案图标保存在 `site/images/public-security-beian.png`，来源为备案平台自身使用的 `https://beian.mps.gov.cn/img/logo01.dd7ff50e.png`，网页从本站加载图片。电脑端备案号并排、手机端分行；发布和校验记录保存在 `work/public-security-20260915/`。

2026-10-01 单独更新状态后端：加入腾讯云 / 内网切换、内网 8 张 GPU 指标，默认刷新改为 30 秒，提供 30 / 60 / 600 秒选项。此次宣传网站和视频版本不变，详见 [发布与回退记录](docs/status-20261001.md)。

2026-10-08 主站默认改为中文，英文版迁移至 `/en/`。仅更新页面入口、语言/隐私链接、SEO 语言标记及英文路径的统计白名单；媒体文件保持原字节。详见 [默认语言发布记录](docs/default-language-20261008.md)。

2026-10-09 状态后台新增 8 卡 A100 整体计算 / 显存实时指标，按天和按周查看均值、峰值、趋势、采样覆盖率。每 30 秒持久化，保存 400 天并加入每日备份；长期历史从此次部署开始积累。入口 `/status?server=intranet`，沿用管理员登录。详见 [部署与检查记录](docs/status-gpu-usage-20261009.md)。

2026-10-20 新增 `/status1` 六机总览、`/status3` Windows 详情、`/status4` 苏州双 GPU 服务器详情。腾讯云独立服务每 30 秒通过现有 SSH 路线采集，Windows 另有 SYSTEM 开机采集任务；4090 / 5090 的独立日/周历史和每日备份从当天开始积累。原 `/status`、A100 历史及 `/status2/` 保留，三台苏州主机依赖 Windows 中转持续联网。指标边界、部署及回退见 [六机监控记录](docs/fleet-monitor-20261020.md)，安装说明见 [采集组件](ops/fleet-monitor/README.md)。

## 2. 整体架构

2026-10-26 PRO 6000 重装后的 SSH、监控和固定内核策略已恢复，当前硬件变化及验证见 [恢复记录](docs/pro6000-reinstall-20261026.md)。

2026-10-27 PRO 6000 再次重装为 Ubuntu 24.04.5 / 6.17.0-1032-oem，已恢复原 SSH、监控并保护当前版本，最新入口和硬件复核见 [恢复记录](docs/pro6000-reinstall-20261027.md)。

2026-10-30 新增第二台 PRO 6000（备用地址 `10.243.146.57`），独立云端端口 2227、主机 ID `pro6000-02`，`/status1` 现在为八机总览，`/status5` 可切换两台工作站。第二台保留 Ubuntu 24.04.2 / 6.11.0-17-generic 与当前驱动，接入、硬件差异及备份见 [第二台接入记录](docs/pro6000-02-20261030.md)。

2026-10-27 新增 A100 ↔ RTX 5090 轻量数据交换 Demo，复用原 SSH 路线、独立目录及受限密钥，不改现有网卡/路由/代理。日常限速与命令见 [使用说明](ops/data-transfer-demo/README.md)，双向带宽、校验、续传和稳定性限制见 [实测报告](docs/data-transfer-demo-20261027.md)。

2026-10-25 新增 `/analysis`、`/analysis/cpu`、`/analysis/gpu`。腾讯云 systemd 每半小时运行脱敏任务采集和百炼 `qwen3.7-plus` 分析；页面只读缓存，不因刷新触发付费调用。比较口径、模型与费用估算、密钥管理、部署回退见 [算力分析说明](docs/analysis-20261025.md)。

2026-10-20 合并苏州汽车研究院 Windows 中转源码，并新增独立的 4090 路线：云端 `127.0.0.1:2223` → `192.168.1.111:22`（8×5090 / `user001`），`:2224` → Windows 自身 SSH（`tsari`），`:2225` → `192.168.1.19:22`（8×4090 / `centos`）。三条路线依赖该 Windows 的 SYSTEM 开机任务，源码位于 `ops/windows-ssh-relays/`，与原 Ubuntu / A100 路线分开。4090 已选择安装并通过登录、自动重连验证，原两条路线未重启。入口见 [中转总览](docs/ssh-relays.md)，授权、备份及检查见 [4090 部署记录](docs/rtx4090-relay-20261020.md)。

2026-10-17 新增办公室开发机反向 SSH 隧道：开发机以专用受限密钥主动连接腾讯云，systemd 开机自启、断线重连。`/status2/` 由 Nginx 复用原管理员认证后转发到开发机监控；`ssh -J ubuntu@49.232.60.144 -p 2222 tsari@127.0.0.1` 可跳转登录开发机。两个隧道端口仅监听云端回环地址，不依赖本机 Windows。配置模板位于 `ops/office-tunnel/`，安装脚本为 `scripts/setup-office-tunnel.py`；权限、验证和回退见 [详细说明](docs/office-tunnel-20261017.md)。

```mermaid
flowchart LR
  Visitor[访客浏览器] -->|HTTPS 页面 / 视频 Range| Nginx[Nginx :443]
  Visitor -->|页面与播放事件| Nginx
  Admin[管理员浏览器] -->|statistics / status| Nginx
  Nginx --> Static[public 指向静态版本]
  Nginx -->|127.0.0.1:4180| Flask[Gunicorn / Flask]
  Flask --> DB[(SQLite WAL)]
  Flask --> Geo[离线 IP 地区库]
  Flask --> Snapshot[状态 JSON 与 24 小时趋势]
  Collector[腾讯云 systemd 独立采样进程] -->|每 30 秒| Snapshot
  Remote[腾讯云内网轮询服务] -->|每 30 秒| Snapshot
  Remote -->|完整 8 卡采样| GPUDB[(GPU 使用统计 SQLite)]
  Flask -->|只读日 / 周统计| GPUDB
  GPUDB --> Backup
  Remote -->|OpenVPN 与受限 SSH| Probe[内网 CPU / 内存 / 磁盘 / 8 GPU 探针]
  DB --> Backup[每日 SQLite 一致性备份]
```

- **前端**：原生 HTML、CSS、ES Modules，无 React/Vue；Node.js 只用于构建、开发预览和测试，生产无需常驻 Node 服务。
- **视频**：Nginx 直接分发 MP4，浏览器原生 `<video>` 播放；支持 HTTP 206 范围请求和拖动，不经过 Flask，未接入 COS/CDN 或 HLS 转码。
- **后端**：Flask 3.1.3、Gunicorn 26.2.0，2 个 worker、每个 2 线程，仅监听 `127.0.0.1:4180`。
- **数据**：SQLite 持久化访问及播放；ip2region 离线解析 IP；ua-parser 解析浏览器；psutil 和 Linux procfs 采集系统状态。
- **认证**：Flask HTTP Basic，两个后台及其脚本、接口和导出共用 `GAASD Statistics` realm；生产配置保存密码哈希。
- **运维**：systemd 开机自启和失败重启；Let's Encrypt / certbot 自动续期。

## 3. 代码结构

```text
GAASD-Web/
├─ site/                         前端源码与运行媒体
│  ├─ index.html                 默认中文首页
│  ├─ en/index.html              英文首页与英文媒体入口
│  ├─ en/privacy.html            英文隐私与统计偏好页面
│  ├─ cn/index.html              保留旧中文访问地址，build 不覆盖
│  ├─ cn/privacy.html            中文数据说明及统计偏好入口
│  ├─ app.js                     初始化、传递媒体目录缓存版本
│  ├─ video-catalog.js           两种语言的五段视频及封面、时长、说明
│  ├─ data.js                    video-catalog.js 的兼容导出
│  ├─ cards.js / navigation.js   模块卡片、切换按钮、导航、手机菜单
│  ├─ player.js                  单一 video + dialog 播放器
│  ├─ analytics.js               第一方访问和播放事件采集
│  ├─ style.css                  响应式布局、主题、页脚
│  ├─ privacy.*                  中文数据说明和双语浏览器采集偏好逻辑
│  ├─ images/                    原中文封面、en/ 英文封面及公安备案图标
│  └─ media/                     原路径兼容媒体、present2 中英文媒体
├─ backend/
│  ├─ app.py                     事件接收、认证、报表、CSV、状态读取
│  ├─ database.py                表结构、事务、连接、初始化
│  ├─ geo.py / geo-data/         IPv4/IPv6 地区库、版本和许可证
│  ├─ status_collector.py        独立采样进程
│  ├─ status_remote.py           固定内网服务器的 SSH 轮询
│  ├─ status_probe.py            内网只读状态探针
│  ├─ gpu_metrics.py             NVIDIA GPU 和计算进程指标
│  ├─ gpu_usage.py               8 卡长期采样及北京时间日 / 周汇总
│  ├─ backup.py                  每日数据库备份，保留最近 14 份
│  ├─ import_logs.py             一次性历史日志导入
│  ├─ refresh_agents.py          重新解析已有 User-Agent
│  ├─ dev_server.py              仅本地联调入口和测试账号
│  ├─ ui/                        statistics / status 页面、样式、脚本
│  ├─ tests/                     pytest 测试
│  └─ requirements.txt           生产 Python 直接依赖版本
├─ scripts/
│  ├─ build.mjs                  校验双语入口与媒体、复制到 dist、输出 SHA-256 清单
│  ├─ serve.mjs                  本地静态服务器、Range、后端代理
│  ├─ analytics-dev.mjs          启动本地 Python 后端
│  ├─ prepare-media.mjs          初始网页媒体准备
│  ├─ prepare-present2.mjs       1～4 中英文 MP4 校验、fast-start 无损重封装
│  ├─ prepare-geo.py             准备离线 IP 数据库
│  ├─ deploy.py                  已有服务器的完整静态发布
│  ├─ build-analytics-release.mjs 前端增量媒体和后端联合打包
│  ├─ deploy-analytics.py        联合发布、备份、服务配置、失败回退
│  ├─ backup_project.py          源码、原材料、网站媒体备份
│  ├─ backup_server.py           线上版本、配置、证书、数据库快照备份
│  ├─ backup_common.py           归档及校验公共实现
│  └─ verify_backup.py           跨平台完整读取校验
├─ tests/                        Playwright 页面、语言、统计和状态测试
├─ GAASD-Tutorial/               五段最初的原始视频
├─ GAASD-Develop.pdf、原图及示意图 源材料，纳入项目备份
├─ package.json / package-lock.json
├─ README.md / STATISTICS.md / STATUS.md / BACKUP.md
├─ dist/                         生成产物及 asset-manifest.json
├─ .tools/                       本地 Python / FFmpeg 等环境，不随备份复制
└─ work/                         临时发布包、测试数据、视频制作过程
```

模块分为 01/02“规则驱动的代码”和 03/04“数据驱动的模型”。桌面和平板（宽度 ≥768px）两组纵向排列、每组双列，四张卡片形成 2×2；小屏（宽度 <768px）分组与卡片均纵向排列，形成 1×4。卡片内部在 390px 为左图右文，320px 为上图下文。播放器切换时暂停旧视频，记录当前会话中的进度；关闭时释放请求、恢复焦点。封面灰度来自 CSS，视频本身保留彩色画面。

`site/index.html` 与 `site/cn/index.html` 分别维护两种语言的正文，共享 CSS 和 JavaScript。公共结构调整须同步两份入口；构建不会从英文页生成中文页。英文专用字体、字号和长标题换行通过 `html:lang(en)` 选择器处理，保留既有内容顺序和断点。

当前正式版的英文首屏使用一个 H1 和三个独立陈述：`Layered Software Decoupling.`、`Cross-Domain Reuse & Refactoring.`、`AI-Augmented Visual Development.`。中文对应“分层解耦拆解 / 跨域共用重构 / 图形化AI赋能”。英文大小写和句末标点直接写入 HTML；宽屏文字/视频列比例为 54:46，视频保持 16:9，标题使用 `clamp(32px, 2.95vw, 42px)`、行高 1.16。1200px 起按最长一句的实际宽度逐行两端对齐，字体、字号、字重和字距相同。平板保持左对齐；手机保留 `clamp(22px, calc(8vw - 3.2px), 44px)` 的可读字号，长句自然换行、左对齐，不强制挤成三行。完整修改对照见 [PDF 评审建议落实说明](docs/pdf-feedback-20260928.md)。

产品名称、斜杠、定位分别着色，中英文功能短语使用两组可换行列表。每个短语保持完整，通过列表的负向前导间距和父级裁去装饰性行首分隔点，文字本身不裁切。首页的 CBB 能力强调预制功能模块、跨域共用与应用重构。两种语言应用入口使用 `platform-20260929`，CSS 和共享语言切换沿用 `production-20260928`，Why CBDES 模块使用 `review-feedback-20260928` 缓存版本。

首屏补充三个可直接阅读的缩写全称：顶部公式下方为 CBDES（Computing Base Brain & Development System）；两组产品标题下分别为 CBB（Computing Base Brain）和 GAASD（Graphic AI-Augmented Software Developer）。名称核对自 `GAASD-Develop.pdf` 第 1 页，GAASD 沿用已确认的 AI-Augmented 版本。全称使用 13px 次级灰色文字，手机端同样显示，不依赖悬停提示。更新记录、八种视口截图和检查结果位于 `work/acronyms-20260923/`；仅部署 `index.html` 和 `style.css`，回滚版本为 `/var/www/gaasd-test/releases/20260922T235627`。

## 4. 媒体映射与更新

路径相对于 `site/`，上线后相对于站点根目录。

| 视频             | 英文站 `/en/`                                        | 中文主站 `/`（兼容 `/cn/`）                             | 时长               |
| ---------------- | ----------------------------------------------- | ----------------------------------------- | ------------------ |
| 总览             | `media/present2/en/overview-en-ja-20260914.mp4` | `media/overview.mp4`                      | 28.44 秒           |
| 1 平台与功能软件 | `media/present2/en/platform-20260929.mp4`       | `media/present2/cn/platform-20260929.mp4` | 02:05              |
| 2 AI 辅助开发    | `media/present2/en/ai-assist-20260928.mp4`      | `media/present2/cn/ai-assist-20260928.mp4` | 03:59              |
| 3 神经网络开发   | `media/present2/en/nnide-20260916.mp4`          | `media/present2/cn/nnide-20260916.mp4`    | 英 04:56；中 04:43 |
| 4 VLM / VLA      | `media/present2/en/vla-20260928.mp4`            | `media/present2/cn/vla-20260928.mp4`      | 04:35              |

主站总览为 1080p / 50 fps、英文配音及上英下日字幕，SHA-256：`a228568afc631272e8d0b0ec283cf8331bb73f219cfc3bd5c01308c0a9f70b59`。中文总览 SHA-256：`7b64db3b60a0fbf4a19e1e666f5b90fefddd973db3032c80e47d185cf6b08a1a`。

模块 02 最初来自 `C:\Users\LG-NB\Downloads\present2`；模块 01 于 2026-09-15 更新为 Downloads 中的 `1. gaasd eng.mp4`（主站）和 `1. gaasd chn.mp4`（中文站）。模块 03、04 于 2026-09-16 更新为 `C:\Users\LG-NB\Downloads\gaasd0916` 中的四个新视频。仅做 H.264/AAC 校验及 fast-start 无损重封装，保留视频画面和配音。部署和恢复使用项目内媒体，不依赖 Downloads。旧的媒体地址保留兼容；替换主站总览时不要覆盖中文站仍在使用的 `media/overview.mp4`。

2026-09-28：方向 02/04 更新为 Downloads 中的 `gaasd-ai-en/cn.mp4` 和 `gaasd-vla-en/cn.mp4`，分别为 239.30 秒及 274.77 秒。四个文件已是 fast-start，逐字节复制而不转码；新路径和 SHA-256 见 [发布记录](docs/production-20260928.md) 及外部资源清单。旧地址与其他媒体保留。

模块 01 当前为 1920×1080、30 fps、124.57 秒，使用 `platform` 统计 ID；来源为 `1. gaasd eng2.mp4` / `1. gaasd chn2.mp4`，记录位于 `work/platform-20260929/`。2026-09-15 的 207.04 秒旧视频地址仍保留。

本次文件名中的“2. nnide”经确认对应网站 **03 神经网络开发**，不替换 02 AI 辅助开发。`2. nnide 英.mp4` 用于主站，`2. nnide 中.mp4` 用于中文站；`4. GAASD-VLA-English-Voice-EN-JA-Subtitles-Template-v2-Sound-Outro.mp4` 用于主站 VLA，`4. gaasd vla 中.mp4` 用于中文站 VLA。四段新视频均为 1920×1080、30 fps；NNIDE 英文 296.34 秒、中文 282.64 秒，VLA 两种语言均 274.81 秒。

上述媒体更新的来源文件、部署包、SHA-256 及校验记录位于 `work/media-20260916/`，统计 ID 仍为 `nnide` 和 `vla`，报表延续历史。

2026-09-22 的英文页面使用 `app.js?v=english-20260922`，参数同时传给动态加载的视频目录、卡片和播放器模块。主站封面位于 `site/images/en/*-20260922.webp`，中文站继续使用原图。图片采用 AI 局部编辑翻译界面文字并保留原构图，随后转为 WebP；这是宣传封面的本地化，不表示实际软件界面已改动。原始生成图、提示词及成品路径见 [英文封面制作记录](docs/english-covers-20260922.md)。

四个模块的英文名称以视频片头及用户提供的参考图为准，不另作意译：

| 模块              | 英文名称                                    |
| ----------------- | ------------------------------------------- |
| 01 平台与功能软件 | Graphical Development Platform Base         |
| 02 AI 辅助开发    | LLM-Assisted Graphical Development Platform |
| 03 神经网络开发   | Graphic Neural Network IDE                  |
| 04 VLM / VLA 开发 | Multimodal Model Development Platform       |

英文素材发布包、媒体不变校验和部署回执位于 `work/english-20260922/`。后续首屏排版更新记录位于 `work/hero-layout-20260922/`，包含修改前文件、截图、浏览器几何检查和部署回执；其上一版 `/var/www/gaasd-test/releases/20260922T231116` 保留供回滚。

```powershell
$env:GAASD_FFMPEG = 'C:\工具路径\ffmpeg.exe'
node scripts/prepare-present2.mjs 'C:/Users/LG-NB/Downloads/present2'
npm run build
```

更改媒体地址时修改 `video-catalog.js`，使用新文件名，同步更新两份入口的 `app.js?v=...` 版本参数，再 build。应用会把该参数传给视频目录、卡片和播放器模块，避免缓存继续使用旧地址或旧文案。

## 5. 接口与数据

| 方法与路径                                  | 功能 / 约束                                                 |
| ------------------------------------------- | ----------------------------------------------------------- |
| `POST /api/analytics/events`                | 页面及视频事件；Origin 白名单、8 KiB 请求体、字段与数值校验 |
| `GET /statistics/api/report`                | 管理员报表；日期、关键词、视频、来源、机器人、分页筛选      |
| `GET /statistics/api/export.csv`            | 管理员 CSV，UTF-8 BOM，每次最多 10,000 条                   |
| `GET /status/api/snapshot`                  | 管理员读取最新系统快照                                      |
| `GET /status/api/history`                   | 管理员读取 24 小时趋势                                      |
| `GET /status/api/gpu-usage`                 | 管理员读取 8 卡日 / 周统计；group、count、through 筛选 |
| `GET http://127.0.0.1:4180/internal/health` | 后端内部数据库、地区库健康检查                              |

Nginx 事件接口限流 10 次/秒、burst 60，管理接口 5 次/秒、burst 30。后端仅对本机受信代理读取 Nginx 覆盖的真实 IP 请求头，不采用客户端填写的 IP。后台禁用缓存和搜索引擎索引。

SQLite 使用 WAL 和事务。`visits` 保存访问、IP、地区、浏览器、页面路径和来源；`plays` 保存视频、实际观看时长、播放覆盖率；`legacy_media` 单独保存历史资源请求；`meta` 保存导入等元信息。部署不会清空数据库。

视频按实际播放推进计时，暂停、后台、缓冲和跳转距离不计入。每约 10 秒及关键播放器事件提交快照，乱序或重复上报按最大累计值更新。完成播放要求覆盖率至少 90% 且触发结束；历史 MP4 请求不当作真实播放。默认排除已识别机器人和 `GAASD-QA` 流量。独立 IP 不等于人数，IP 归属地不是精确住址。

前端尊重 Do Not Track 和隐私页开关，自动化浏览器默认不采集；Nginx 基本访问日志仍保留。`/` 与 `/cn/` 按访问路径区分，视频 ID 共用，汇总包含历史记录。更完整的口径和历史回填说明见 [STATISTICS.md](STATISTICS.md)。

两台服务器每 30 秒独立采样，网页默认 30 秒刷新，可选 30 / 60 / 600 秒；接口仅读取 JSON 或固定 GPU 统计库。`server=cloud` / `server=intranet` 选择数据源，分别保存每分钟聚合的 24 小时趋势。内网显示 8 张 A100 GPU，并保存 400 天完整聚合采样用于日 / 周汇总（计算取均值，显存取合计，缺测不计为 0）；快照超过 90 秒或内网采集失败时提示异常。后台不提供重启或修改服务器的功能。整机或公网不可用时此页也可能不可达，不能替代外部监控。详见 [STATUS.md](STATUS.md) 和 [本次发布记录](docs/status-20261001.md)。

## 6. 本地开发与检查

已验证：Windows、Node.js 20.11.1、npm 10.2.4、Python 3.12、Google Chrome。前端依赖由 `npm ci` 按锁文件安装，Python 使用虚拟环境。

```powershell
Set-Location D:\Code\GAASD-Web
npm ci
python -m venv .tools/analytics-venv
& .tools/analytics-venv/Scripts/python.exe -m pip install -r backend/requirements.txt
& .tools/analytics-venv/Scripts/python.exe -m pip install pytest ruff
# 完整备份已包含地区库；只有缺少 .xdb 时才需要下一条
& .tools/analytics-venv/Scripts/python.exe scripts/prepare-geo.py
npm run dev
```

网页默认 `http://127.0.0.1:4173`。另开终端运行 `npm run dev:analytics` 启动 4180 后端，4173 代理后台路径。本地账号 `qa` / `local-test-only` 仅用于开发入口，生产不使用此账号。Windows 前端开发不需要启动 Linux 采样进程；状态接口无快照时会显示尚未准备好，状态测试使用独立预览快照。

```powershell
npm run format:check
npm run lint
npm run typecheck
npm run build
& .tools/analytics-venv/Scripts/python.exe -m pytest -q
& .tools/analytics-venv/Scripts/python.exe -m ruff check backend scripts
npm test
npx playwright test -c playwright.videos.config.mjs
npm run test:analytics
npx playwright test -c playwright.status.config.mjs
```

`build` 校验两份独立的 HTML 入口及两种语言媒体，复制源码到 `dist/` 并输出 `dist/asset-manifest.json`。浏览器测试前先 build，测试可自动启动本地服务。报告在 `playwright-report/` 及 `work/*-test-report/`，截图在对应 `work/` 子目录。移动端为 Chrome 模拟，不代表实体 iPhone/Safari 验收。

本次首屏排版更新通过 format:check、lint、typecheck、构建和本地页面测试（15 项通过、9 项重复检查按配置跳过）。发布后在 `https://gaasd.com` 通过全部 8 项双语视频与隐私页检查，以及 1920、1440、1024、390、320、768、1199、1200px 的首屏几何检查。中文桌面截图与修改前逐字节一致，无 JavaScript 异常；46 个部署文件校验通过，Nginx、统计和状态采集服务正常。截图及详细数值见 `work/hero-layout-20260922/online/`。现有后端测试集包含 37 项，本次未修改后端、未重跑后端测试。后续结果以实际最新运行输出为准。

## 7. 发布和回滚

仅改网页或视频用**完整静态发布**，同时修改后端用**联合发布**。以下脚本针对已经配置的服务器，不是空白服务器的一键安装器。

完整静态发布：

```powershell
npm run build
$release = Get-Date -Format 'yyyyMMddTHHmmss'
tar.exe -cf "work/gaasd-release-$release.tar" -C dist .
scp "work/gaasd-release-$release.tar" ubuntu@49.232.60.144:/tmp/
scp scripts/deploy.py ubuntu@49.232.60.144:/tmp/gaasd-deploy.py
ssh ubuntu@49.232.60.144 "sudo python3 /tmp/gaasd-deploy.py $release"
```

前后端联合发布：

```powershell
npm run build
$release = Get-Date -Format 'yyyyMMddTHHmmss'
node scripts/build-analytics-release.mjs $release
scp "work/gaasd-analytics-$release.tar" ubuntu@49.232.60.144:/tmp/
scp scripts/deploy-analytics.py ubuntu@49.232.60.144:/tmp/gaasd-deploy-analytics.py
ssh ubuntu@49.232.60.144 "sudo python3 /tmp/gaasd-deploy-analytics.py $release"
```

静态发布核验所有 SHA-256、检查 Nginx，再原子切换 `public`，不改数据库或后端。联合发布先备份配置和数据库，创建版本、检查后端和采集服务，再切换；失败时尝试恢复原配置和版本。联合包包含 `media/present2/` 和 `images/en/`，复用服务器已有的原中文总览、兼容媒体及原封面。

不要原地修改已发布版本。静态回滚将 `public` 原子切回旧目录；后端回滚需匹配配置并重启服务，数据库恢复另行处理。完整步骤见 [BACKUP.md](BACKUP.md)。

```powershell
$env:GAASD_TEST_URL = 'https://gaasd.com'
npx playwright test -c playwright.videos.config.mjs
Remove-Item Env:GAASD_TEST_URL
```

生产测试会下载真实视频、占用流量，应按变更范围选择检查。

## 8. 运维位置与排查

| 路径 / 服务                                   | 用途                                 |
| --------------------------------------------- | ------------------------------------ |
| `/etc/nginx/sites-available/gaasd-test`       | 域名、HTTP/HTTPS、证书、静态根目录   |
| `/etc/nginx/snippets/gaasd-analytics.conf`    | 事件、statistics、status 代理        |
| `/etc/nginx/conf.d/gaasd-analytics-rate.conf` | 限流区域                             |
| `/etc/gaasd-analytics/config.json`            | 数据路径、账号哈希、来源和代理设置   |
| `/etc/gaasd-analytics/admin-credentials.json` | 初始管理员登录信息，root-only        |
| `/var/lib/gaasd-analytics/analytics.sqlite3`  | 持久统计数据库                       |
| `/var/lib/gaasd-analytics/status/`            | 腾讯云 latest.json、history.json；intranet/ 保存内网快照、历史、连接状态 |
| `/var/lib/gaasd-analytics/backups/`           | 最近 14 份每日数据库备份             |
| `/etc/letsencrypt/live/gaasd.com/`            | HTTPS 证书链接                       |
| `/var/log/nginx/gaasd-test.access.log*`       | 请求日志，每日轮换、保留 14 份       |
| `gaasd-analytics.service`                     | Flask/Gunicorn，非特权用户运行       |
| `gaasd-status-collector.service`              | 独立采样，192 MiB 内存、20% CPU 配额 |
| `gaasd-status-intranet.service`               | 内网 SSH 轮询，30 秒间隔，开机自启 |
| `gaasd-analytics-backup.timer`                | 每天服务器北京时间 03:15 数据库备份  |
| `certbot.timer`                               | 证书续期                             |

```bash
readlink -f /var/www/gaasd-test/public
readlink -f /opt/gaasd-analytics/current
sudo nginx -t
systemctl is-active nginx gaasd-analytics gaasd-status-collector
sudo journalctl -u gaasd-analytics.service -n 50
sudo journalctl -u gaasd-status-collector.service -n 50
curl --fail http://127.0.0.1:4180/internal/health
sudo systemctl list-timers gaasd-analytics-backup.timer certbot.timer
```

404 核对活动目录和资源路径；视频不能拖动检查 Range 是否返回 206；502 检查 Gunicorn；状态过期检查 collector；地区缺失检查 geo-data；HTTPS 失败检查证书及 certbot 日志。

## 9. 完整备份

2026-09-28 发布另存了发布前完整静态站和本次源码/媒体增量，地址及恢复关系见 [发布记录](docs/production-20260928.md)。下述 09-24 完整运行快照属于历史基线，不包含本次新增四段视频。

最近一次包含数据库和系统配置的完整运行备份为 2026-09-24 的备份集 **`20260924T102025`**，本地目录 **`D:\Code\GAASD-Web-Backups\20260924T102025\`**，服务器目录 **`/var/backups/gaasd-web/full/20260924T102025/`**。两端保存同一组源码包、运行快照包及 SHA-256 校验文件，不放入网站公开目录。本次覆盖英文文案和封面、中英文最新视频、桌面与手机标题两端对齐，以及统计和状态后台；前端版本为 `20260923T002235`，后端版本为 `20260914T201120`。备份目录中的 `backup-set.json` 记录实际校验结果及快照时间。

历史完整备份 **`20260914T213529`** 继续保留在两端原目录，不覆盖。这是模块 01 于 2026-09-15 更新前的旧快照；恢复当前网站应使用最新备份集。

项目包包含源码、锁文件、运行媒体、原始视频/PDF/图片、文档和测试。运行包包含当前实际部署版本、SQLite 在线一致性快照、状态历史、每日数据备份、Nginx、systemd、管理员配置和 HTTPS 证书。它是应用级快照，不是腾讯云整机镜像。

依赖目录、虚拟环境、临时 work、模型缓存和重复测试报告不打包，依赖可按锁文件重建。Downloads 中的 present2 不另存副本，项目内已包含运行所需视频。完整运行备份含 IP 数据、管理员凭据和证书私钥，保存在受限目录。

整站备份为本次手动快照；既有每日数据库备份继续运行，并不会自动每天复制整站到本机。后续重复备份、校验、双端保存和恢复见 [BACKUP.md](BACKUP.md)。
