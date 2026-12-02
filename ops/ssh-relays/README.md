# SSH 通道源码与恢复入口

全部端口、用途、登录命令及最新核验见 [通道总表](../../docs/ssh-relays.md)。本目录统一索引现有实现，不替换运行中的服务。

## 实现分类

| 类型 | 安装器 / 模板 | 启动方式 |
| --- | --- | --- |
| Ubuntu 3060 Ti，SSH + 监控网页 | `scripts/setup-office-tunnel.py --profile office`；`ops/office-tunnel/` | Linux systemd |
| PRO6000 01–04、工控机、HIL、幻16，纯 SSH | 同一安装器；`ops/pro6000-tunnel/` 的三个 SSH 模板 | 各机独立 systemd |
| 研究院 Windows、8×5090、8×4090 | `ops/windows-ssh-relays/` | Windows 三个独立 SYSTEM 计划任务 |
| A100 | 已有腾讯云 OpenVPN + SSH ProxyJump | 沿用原网络，不由本安装器管理 |
| PPU | `ops/ppu-monitor/` 的访问说明及检查脚本 | 阿里云 Windows 奇安信 VPN + 多级 ProxyJump |

### Linux profile 与端口

| profile | 云端回环端口 | 服务 / 两端专用账户 |
| --- | --- | --- |
| `office` | 2222、18765 | `gaasd-office-tunnel` |
| `pro6000` | 2226 | `gaasd-pro6000-tunnel` |
| `pro6000-02` | 2227 | `gaasd-pro6000-02-tunnel` |
| `pro6000-03` | 2228 | `gaasd-pro6000-03-tunnel` |
| `pro6000-04` | 2229 | `gaasd-pro6000-04-tunnel` |
| `field` | 2230 | `gaasd-field-tunnel` |
| `hil4090` | 2231 | `gaasd-hil4090-tunnel` |
| `huan16` | 2232 | `gaasd-huan16-tunnel` |

纯 SSH profile 只将云端 `127.0.0.1:PORT` 映射到目标自身 `127.0.0.1:22`，不会自动创建监控网页或修改 Nginx。`office` 另外映射 `18765 → 8765`，`cloud-web` 阶段只适用于原办公室配置。

## 新建 / 恢复纯 SSH 通道

先检查目标身份和云端端口、账户、已有配置，确定 profile 后再部署。没有监听不等于空闲可重用：离线机器的已分配端口仍然保留。未登记端口也应先核实用途。

1. 将 `scripts/setup-office-tunnel.py`、`ops/pro6000-tunnel/ssh_config`、`cloud-sshd-match.conf`、`gaasd-pro6000-tunnel.service` 放入两端一个暂存目录，例如 `/tmp/gaasd-relay-setup`。模板文件名保留，安装器按 profile 替换账户、路径和端口。
2. **在目标 Linux 上**生成独立服务账户和密钥。以下以幻16为例，执行时把 profile 改为实际机器：

   ```sh
   sudo python3 /tmp/gaasd-relay-setup/setup-office-tunnel.py \
     --profile huan16 office-prepare --source /tmp/gaasd-relay-setup
   ```

3. 只将上一步输出的公钥保存到腾讯云，再**在腾讯云上**授权：

   ```sh
   sudo python3 /tmp/gaasd-relay-setup/setup-office-tunnel.py \
     --profile huan16 cloud-authorize --source /tmp/gaasd-relay-setup \
     --public-key /tmp/gaasd-relay-setup/target-tunnel.pub
   ```

4. 从已可信的腾讯云管理连接读取 `/etc/ssh/ssh_host_ed25519_key.pub`，只把这个主机公钥交给目标机。在**目标 Linux 上**运行：

   ```sh
   sudo python3 /tmp/gaasd-relay-setup/setup-office-tunnel.py \
     --profile huan16 office-start --source /tmp/gaasd-relay-setup \
     --host-key /tmp/gaasd-relay-setup/cloud-host.pub
   ```

5. 人员登录公钥需另外分别授权到腾讯云 `ubuntu` 和目标登录用户；保留原授权并备份，不能用隧道专用密钥登录人员账号。核对目标主机公钥后，验证 `ssh -o BatchMode=yes -J ubuntu@49.232.60.144 -p 2232 adam@127.0.0.1 hostname`。

安装器仅在目标 Linux 以 root 执行。它在修改云端 sshd 前备份，校验通过后 reload；已有专用公钥或受管配置不一致时拒绝覆盖。重装系统后必须人工核对新机器身份并有选择地更新旧授权，不能直接删除所有 known_hosts 或覆盖整份 sshd_config。

原办公室和 Windows 的详细安装步骤继续按各自目录说明执行。Windows 选择安装需要显式 `-Name`，不能因同步仓库而重新安装全部任务。

## 自启、重连与停止

Linux 使用 `Restart=always`、10 秒重试，20 秒 SSH 保活、连续 3 次未响应退出；服务为系统级 `multi-user.target` 自启，不依赖桌面登录。Windows 使用原 SYSTEM 开机及 5 分钟补启动任务，监督脚本负责退避重连。每台设备需有可用网络并保持唤醒。

```sh
# 在目标 Linux 上，以实际 profile 对应服务名替换
systemctl is-enabled gaasd-huan16-tunnel
systemctl status gaasd-huan16-tunnel
sudo journalctl -u gaasd-huan16-tunnel -n 50 --no-pager
sudo systemctl restart gaasd-huan16-tunnel
sudo systemctl disable --now gaasd-huan16-tunnel  # 仅需停用时执行
```

停止反向通道前保留另一条管理连接。云端检查用 `sudo ss -ltnp 'sport = :2232'`；只对明确归属的通道操作，不重启整台云服务器、批量终止 sshd 或覆盖全局配置。

## 客户端快捷配置

[client-ssh.example.conf](client-ssh.example.conf) 给出所有已登记机器、A100 与 PPU 的别名。审阅后合并到自己的 `~/.ssh/config`，不要覆盖现有配置；按实际私钥名修改 IdentityFile。首次使用仍需核对主机指纹。

仓库不保存私钥、密码、VPN 账号、实际 authorized_keys、完整 sshd_config、生产监控配置或运行日志。推送本目录不会启动或重部署任何通道。
