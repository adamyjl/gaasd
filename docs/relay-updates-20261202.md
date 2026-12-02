# 现场工控机、4090 HIL 与幻16反向通道汇总

本次将此前已部署的现场工控机、2026-11-29 的 HIL、2026-12-02 的幻16补入统一安装器和端口表，代码同步不会触发生产服务重新部署。

## 新增三条独立路线

| 设备 | 目标用户 | 备用直连地址 | 云端回环入口 | profile |
| --- | --- | --- | --- | --- |
| 现场车端工控机 | sunclouder | 10.243.30.171 | 2230 | field |
| RTX 4090 HIL 台架 | abc | 10.10.18.201 | 2231 | hil4090 |
| 幻16笔记本 | adam | 10.243.118.136 | 2232 | huan16 |

各机器主动连接 `49.232.60.144:22`。隧道账户和服务名分别是 `gaasd-field-tunnel`、`gaasd-hil4090-tunnel`、`gaasd-huan16-tunnel`。每个账户只允许自己分配的云端回环端口，目标是该机器的 `127.0.0.1:22`。无需新增公网防火墙端口，人员通过腾讯云 `ubuntu` 使用 ProxyJump 访问。

三条通道均复用已有 OpenSSH、systemd 与 `ops/pro6000-tunnel/` 模板。`scripts/setup-office-tunnel.py` 已合并三个 profile，保留 office 和四台 PRO6000 的原端口；本次没有安装 frp、升级系统、改变网卡或 ZeroTier 配置。

## 两类密钥

人员公钥授权与隧道身份分开管理：本机 LG 的 RSA 公钥以及各次用户明确提供的公钥加入对应登录用户；HIL、幻16的用户出站公钥也加入腾讯云 `ubuntu`，实测可登录。隧道则另建 Ed25519 密钥，仅授权专用非登录账户。

私钥只留在生成它的机器，云端只接收公钥。GitHub 不保存任何实际公钥授权清单、私钥、密码、known_hosts、完整服务器配置或运行日志。两端主机指纹通过既有可信 SSH 核对，未关闭主机密钥校验。

## 实际部署记录

| 项目 | HIL | 幻16 |
| --- | --- | --- |
| 系统（部署时） | Ubuntu 20.04.6，5.15.0-101-generic | Ubuntu 24.04.5，7.0.0-43-generic |
| 云端 sshd 备份 | `/var/backups/gaasd-office-tunnel/20261129T025345874958Z/sshd_config` | `/var/backups/gaasd-office-tunnel/20261202T021535515913Z/sshd_config` |
| 配置目录 | `/etc/gaasd-hil4090-tunnel` | `/etc/gaasd-huan16-tunnel` |
| 目标端安装脚本 | `/home/abc/.local/share/gaasd-hil4090-setup/` | `/home/adam/.local/share/gaasd-huan16-setup/` |
| 出站网络（部署时） | usb0 经物理网络网关 | wlo1 经 Wi-Fi 网关 |
| 自动恢复 | 仅终止新隧道进程后自动恢复，免密复测通过 | 同样通过，NRestarts 从 0 增至 1 |

上述运行目录内的 `provision.py` 是当时的安装器副本；恢复部署使用仓库中的统一 `setup-office-tunnel.py`，不要把某台机器的私钥或完整运行目录复制到另一台。

HIL、幻16均已核验 systemd enabled 和 active；人员两跳公钥签名登录成功。幻16另一个用户提供的公钥已在两端确认接受，完整签名验证需由持有该私钥的用户完成。原有 SSH/Nginx 主进程和既有端口保持正常，主站 HTTP 200。没有重启整机或测试休眠恢复；设备必须保持开机联网且唤醒。

2026-12-02 的全量连通性快照见 [总表](ssh-relays.md)：7 条反向 SSH 实登成功，PRO6000 02–04 和 HIL 当时未监听；未据此删除或复用其端口。额外发现的 22443/22445 用途待核对，保留原状。A100 OpenVPN 路线验证成功，阿里云公网入口从本机测试超时，因此未重新声称 PPU 链路可用。

## 仓库验证范围

本次针对安装器的 Python 语法与 Ruff、所有 Linux profile 的渲染配置、客户端别名的 `ssh -G` 解析、既有 Windows 中转测试及文档链接进行检查。配置生成检查不修改服务，也不能替代真实网络验证。实际网络检查仅为上面明确列出的只读登录；本次同步没有重新部署任何机器或发布网站。
