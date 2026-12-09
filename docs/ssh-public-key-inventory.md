# SSH 公钥命名与机器授权清单

实时采集窗口：**2026-12-09 14:35—14:49（北京时间）**。本次为只读盘点，没有修改公钥注释、授权文件、权限、SSH 配置或中转服务。

范围：**16 台远端机器 + LG-NB 本机**。其中 **9 台远端机器**的主要 SSH 登录账户已实时读取，**7 台远端机器未完成当前授权核验**；本机作为出站身份补充。共登记 **74 把不同公钥**：56 把出现在已读取的入站授权文件，27 把出现在出站 `.pub` 文件，二者有交集，不能直接相加。

本表不是全系统认证审计：多数 Linux 机器仅有主登录用户的读取权限，其他用户及 root 的授权未核验。未取得逐把私钥，因此“授权文件存在”不等于每把密钥都已完成签名登录测试。

## 命名与阅读规则

- `K01` 等编号是本文的稳定索引；名称是便于维护的**文档别名**，没有重命名服务器文件或更改原公钥末尾注释。后续新增密钥应追加编号，不重排旧编号。
- **SHA256 指纹是唯一标识**。同一指纹跨机器复用一个编号；同名注释、不同指纹必须分开。名称仅由本次公钥文件、原注释及此前用户明确提供的用途确定；无法确认自然人身份的条目标明按注释命名或待确认。
- “入站授权”说明谁可以认证到该账户；“出站公钥文件”说明机器上保存了哪把公共身份，不能据此认定它已在其他服务器获准登录。
- 人员 / 通用公钥、反向隧道公钥、监控采集公钥分别登记。`restrict` 本身不等于禁用 shell；只有固定命令、账户和 sshd 策略共同决定权限。
- 按此次用户要求发布名称、完整指纹、账户映射与限制摘要；不提交公钥 Base64 正文、完整 `authorized_keys`、私钥、密码、known_hosts 或实际运行配置。

## 机器总览

| 机器 | 常用登录账户 | 入口 | 本次状态 | 已读入站不同公钥数 |
| --- | --- | --- | --- | --- |
| 清华 · 腾讯云中转服务器 | `ubuntu` | `49.232.60.144:22` | 主要登录账户已实时读取；含专用隧道账户 | 29 |
| 清华 · 8×A100 | `aiusr` | `腾讯云 → 192.168.2.201:2202` | 主要登录账户已实时读取 | 17 |
| 研究院 · 8×RTX 4090 | `centos` | `腾讯云 127.0.0.1:2225` | 主要登录账户已实时读取 | 11 |
| 研究院 · 8×RTX 5090 | `user001` | `腾讯云 127.0.0.1:2223` | 主要登录账户已实时读取 | 13 |
| 研究院办公室 · Ubuntu 3060 Ti | `tsari` | `腾讯云 127.0.0.1:2222` | 主要登录账户已实时读取 | 3 |
| 研究院 · Windows 中转机 | `tsari` | `腾讯云 127.0.0.1:2224` | 主要登录账户已实时读取 | 6 |
| 清华办公室 · PRO6000 01 | `lenovo` | `腾讯云 127.0.0.1:2226` | 主要登录账户已实时读取 | 3 |
| 清华办公室 · PRO6000 02 | `lenovo` | `腾讯云 127.0.0.1:2227` | 未核验：云端转发入口不可达，ZeroTier 备用连接超时 | 未知 |
| 清华办公室 · PRO6000 03 | `lenovo` | `腾讯云 127.0.0.1:2228` | 未核验：云端转发入口不可达，ZeroTier 备用连接超时 | 未知 |
| 清华办公室 · PRO6000 04 | `lenovo` | `腾讯云 127.0.0.1:2229` | 未核验：云端转发入口不可达，ZeroTier 备用连接超时 | 未知 |
| 现场车端工控机 | `sunclouder` | `腾讯云 127.0.0.1:2230` | 主要登录账户已实时读取 | 3 |
| RTX 4090 HIL 台架 | `abc` | `腾讯云 127.0.0.1:2231` | 未核验：云端转发入口不可达，ZeroTier 备用连接超时 | 未知 |
| 幻16笔记本 | `adam` | `腾讯云 127.0.0.1:2232` | 未核验：云端转发入口不可达，ZeroTier 备用连接超时 | 未知 |
| 阿里云 · Windows 中转服务器 | `Administrator` | `47.110.142.63:22` | 主要登录账户已实时读取 | 4 |
| PPU 内网跳板 | `root` | `阿里云 VPN → 172.30.61.195:22224` | 未核验：VPN 内跳板不可达，后级不能独立判断 | 未知 |
| 16×PPU 计算服务器 | `root` | `PPU 内网跳板 → 172.25.17.33:22` | 未核验：VPN 内跳板不可达，后级不能独立判断 | 未知 |
| LG-NB 本机（客户端补充） | `LG-NB` | `本地 DESKTOP-MEKHBOI` | 已核对客户端公钥；已查路径未见入站授权文件 | — |

腾讯云 29 把 = `ubuntu` 的 18 把 + 11 个隧道账户各 1 把；`root` 的已读 `authorized_keys` 为空。阿里云 4 把位于 Administrators 组共用授权文件。A100 的 17 把对应原文件 19 条授权行。

本机直连阿里云公网 22 超时，本次通过腾讯云 → A100 → 阿里云读取成功。再从阿里云连接 `172.30.61.195:22224` 超时，因此不能断言 PPU 跳板或计算机已关机，也不能据此推断它们的授权文件内容。

## 公钥统一命名表

### 通用或业务登录

| 编号 | 名称 | 算法 | 原始注释 | 完整 SHA256 指纹 |
| --- | --- | --- | --- | --- |
| <a id="k01"></a>K01 | LG-NB 维护电脑 · RSA | ssh-rsa | lg-nb@DESKTOP-MEKHBOI | `SHA256:E8yG4UtPspvZ3Z/H1FZpi2iDBaOpmZ8alpA43beyMhg` |
| <a id="k02"></a>K02 | adamyjl 电脑 · RSA | ssh-rsa | adamy@adamyjl | `SHA256:/Kz39nkeINt+jRI0PjLYCk/OZ2UErMktPlUv540krZs` |
| <a id="k03"></a>K03 | MXH_TK16P 笔记本 · RSA（按注释命名） | ssh-rsa | 22748@MXH_TK16P | `SHA256:1QPEowyQSH4mOUQOYbYXrWgyFBoiUgC1P5fe/d1Zc98` |
| <a id="k04"></a>K04 | 双清办公室笔记本 / MXH_TK16P · Ed25519 | ssh-ed25519 | 22748@MXH_TK16P | `SHA256:l2UnDI9OB6kfhPxb4LQ2dDLcFbAFVzTTrYsMhCyMN08` |
| <a id="k05"></a>K05 | A100 aiusr 通用出站 · RSA | ssh-rsa | aiusr@user | `SHA256:/6KKNaW+IQ2JZJjnY9/2gFTv9PWKaFSfvDXmPhXK5E4` |
| <a id="k06"></a>K06 | 3060 Ti tsari 通用出站 · RSA | ssh-rsa | tsari@tsari | `SHA256:9ywGRXf5nVD/VF4nx/285EhT2Ay7tLFZRUHe/+gGz04` |
| <a id="k07"></a>K07 | 研究院 Windows 中转机通用出站 · Ed25519 | ssh-ed25519 | user001@192.168.1.111 | `SHA256:gJCcreMGGWNZKa5hENLjNSRNOemP5kLOEAXkLwbmBzI` |
| <a id="k09"></a>K09 | orin 电脑 · Ed25519 | ssh-ed25519 | orin | `SHA256:cWys7Vpp7rZ3DKyZAsVbcK8HZNF3QvsIPpVlg3hq250` |
| <a id="k10"></a>K10 | xwb-yin-jump 电脑 · RSA | ssh-rsa | xwb-yin-jump | `SHA256:rQG8k6jszGF7ZAMSk+LSvCk8XlDIW7E38QaZjLOSV/4` |
| <a id="k11"></a>K11 | 1462950802 用户公钥 · RSA | ssh-rsa | 1462950802@qq.com | `SHA256:IC/DYzGJ9zMB/UZMkFoVURtF8sBhrPWYjI3DpsjVqCA` |
| <a id="k12"></a>K12 | HYK / houyukun 用户公钥 | ssh-rsa | houyukun.nwpu.edu.cn@mail.nwpu.edu.cn | `SHA256:EbNOTK5kpbZx+KUCQLsa0fYUMSR7auEEyqVBLU6ZQDI` |
| <a id="k13"></a>K13 | zhaokun 用户公钥 · RSA | ssh-rsa | zhaokun | `SHA256:BHOJ4w7aO8BYbBL5G5VRznTcw6psp0jwzfnn3O/H7cw` |
| <a id="k14"></a>K14 | fxm0830 用户公钥 · RSA | ssh-rsa | fxm0830@foxmail.com | `SHA256:SdxAR+2ibeIkHaRMY0d+fZ6oOj6oX6yA8HfTzssg2no` |
| <a id="k15"></a>K15 | WGQ 用户公钥 · Ed25519（2026-12-09） | ssh-ed25519 | wgq_1035523521@163.com | `SHA256:xRJoy4gcgKyQTlLor8RJWjlQe4SWR781b2Fv0Ly60k4` |
| <a id="k17"></a>K17 | HIL abc 通用出站 · Ed25519 | ssh-ed25519 | abc@hil4090 | `SHA256:sSsMqpn212f0zmwimGY7SYhUbeZlAc98Ajsths6VVvk` |
| <a id="k18"></a>K18 | 幻16 adam 通用出站 · Ed25519 | ssh-ed25519 | adamyjl | `SHA256:wtrd7Xl2rjobaoet7a4PqonpaZCaT8B/MStKB/l90Po` |
| <a id="k19"></a>K19 | 幻16接入时提供的第二把公钥 · Ed25519（持有人待确认） | ssh-ed25519 | 无注释 | `SHA256:h/G8oy5MmV0Exb5iA9JJrKHNxyTN4OYO+AfAdOLv5K4` |
| <a id="k20"></a>K20 | aiusr@user 另一把 Ed25519（区别于 A100 当前出站 RSA） | ssh-ed25519 | aiusr@user | `SHA256:DLnWlOnvNzt8sKQUs3DyVPeJbac7GXHa09ZQyiPxrDQ` |
| <a id="k21"></a>K21 | A100 占位邮箱注释公钥（持有人待确认） | ssh-rsa | your_email@example.com | `SHA256:4aNYxKagwuWjgFvoGSM4DqqVY19zMtEn1XnIE+hBAqg` |
| <a id="k22"></a>K22 | A100 gaasd 注释公钥（具体来源待确认） | ssh-ed25519 | gaasd | `SHA256:RQzvq/UcVQjp1Ra1QAQBD74UIYyEkF4mAg+jXsSzkqU` |
| <a id="k23"></a>K23 | 1045772737@qq.com 授权公钥（按注释命名） | ssh-rsa | 1045772737@qq.com | `SHA256:jKJkq+Xg0o2sgKS5k9ad95MedxLPf8sS0cTjS5QXCqk` |
| <a id="k24"></a>K24 | aicc@DESKTOP-BOFUM5G 授权公钥（按注释命名） | ssh-rsa | aicc@DESKTOP-BOFUM5G | `SHA256:T7bx0wn+gga5dfo8NO0EB8C/JSee4y5kq2V9j0gtYok` |
| <a id="k25"></a>K25 | chengh22@mails.tsinghua.edu.cn 授权公钥（按注释命名） | ssh-ed25519 | chengh22@mails.tsinghua.edu.cn | `SHA256:XnZ5vemXyaH8MRxkcWnzAWCmCB9Ed/Cg4/j5hZRLVfE` |
| <a id="k26"></a>K26 | codex-gea-migration-20260928 授权公钥（按注释命名） | ssh-ed25519 | codex-gea-migration-20260928 | `SHA256:sPL8GyIP1PcDkeYiHYPLGoeqtJjY1GEYlbIJeOwvVFQ` |
| <a id="k27"></a>K27 | falconlipschitz@gmail.com 授权公钥（按注释命名） | ssh-rsa | falconlipschitz@gmail.com | `SHA256:PXXcXMjFQE/uYQLGgLUXD9xyd9Bxzr+dcwbcVQkLY6w` |
| <a id="k28"></a>K28 | gxj@gxj-Dell-G15-5511 授权公钥（按注释命名） | ssh-rsa | gxj@gxj-Dell-G15-5511 | `SHA256:OirYlA/c7anMxhZoKeh6cpl6f0/xdPq8wyII3stXbLc` |
| <a id="k29"></a>K29 | ls-laptop 授权公钥（按注释命名） | ssh-rsa | ls-laptop | `SHA256:5abWPRahumCf2S9Ra/MuLRraAjvvum6ElLt9CTC1Yao` |
| <a id="k30"></a>K30 | mac_to_glm 授权公钥（按注释命名） | ssh-ed25519 | mac_to_glm | `SHA256:A1nIgrm2sEX93fQE66Q2WQ68ogTR9CRTOxP/ZjjCgtw` |
| <a id="k31"></a>K31 | rmf-automation@ws 授权公钥（按注释命名） | ssh-ed25519 | rmf-automation@ws | `SHA256:mJuhJvEqng3kX+g9pj3mGDpkrKsP0RIJSOtEZ0s6UIc` |
| <a id="k32"></a>K32 | wbpan@DESKTOP-M81P0MV 授权公钥（按注释命名） | ssh-rsa | wbpan@DESKTOP-M81P0MV | `SHA256:AElrVcfHg9GWzCBiFSJqoAA3gCxiNtXKWeK/IHYtz7w` |
| <a id="k33"></a>K33 | worldengine-migration-4090D-to-tsari-20260928 授权公钥（按注释命名） | ssh-ed25519 | worldengine-migration-4090D-to-tsari-20260928 | `SHA256:8J058AjkFDt5RmvIZVNHMETrRsd9c9jO94UtVfDH2XM` |
| <a id="k34"></a>K34 | xcls@xcls-Dell-G15-5520 授权公钥（按注释命名） | ssh-rsa | xcls@xcls-Dell-G15-5520 | `SHA256:ujMq8hAzYb2Q5pLSIFAwA3QJnR5uQSNCQZJRHvrvPkY` |
| <a id="k35"></a>K35 | xcls@xcls-Victus-by-HP-15L-Gaming-Desktop-TG02-2xxx 授权公钥（按注释命名） | ssh-rsa | xcls@xcls-Victus-by-HP-15L-Gaming-Desktop-TG02-2xxx | `SHA256:KVMAhkOIKmWw1DcuaRzW+/sdRRy4oqwY/syEDQmQXjc` |
| <a id="k36"></a>K36 | yourname-rmf-aiusr 授权公钥（按注释命名） | ssh-ed25519 | yourname-rmf-aiusr | `SHA256:bjo00MVWwdFua73KGdSf9vkOQ9wkP7tXZAm0DrxL23o` |
| <a id="k37"></a>K37 | zhenghaotian 授权公钥（按注释命名） | ssh-ed25519 | zhenghaotian | `SHA256:Y4e0Zd4JPyF2royEErjbgJfH5v4BHClD94BQgGE2es0` |
| <a id="k38"></a>K38 | zhenghaotian@LAPTOP-VBIOFNMF 授权公钥（按注释命名） | ssh-rsa | zhenghaotian@LAPTOP-VBIOFNMF | `SHA256:YAjzgDA9LIFA8qOoiA8otUJh2zLjUZ/Qx3bObNwgkvo` |

### 隧道专用

| 编号 | 名称 | 算法 | 原始注释 | 完整 SHA256 指纹 |
| --- | --- | --- | --- | --- |
| <a id="k39"></a>K39 | 3060 Ti → 腾讯云反向隧道 | ssh-ed25519 | gaasd-office-tunnel | `SHA256:V+VBmL4/FsjSG6kVF2QZWMTjPN82eq4j7DbKmKtPSkA` |
| <a id="k40"></a>K40 | HIL 台架 → 腾讯云反向隧道 | ssh-ed25519 | gaasd-hil4090-tunnel | `SHA256:AfE9FYnav6QNaP+D+kj9LxCpWe+OQo+Nl0GiR1zINOg` |
| <a id="k41"></a>K41 | PRO6000 01 → 腾讯云反向隧道 | ssh-ed25519 | gaasd-pro6000-tunnel | `SHA256:ZDsn3d64l7fEGzgs8mWwmsT3jzyvv86nb44kfOmmP/c` |
| <a id="k42"></a>K42 | PRO6000 02 → 腾讯云反向隧道 | ssh-ed25519 | gaasd-pro6000-02-tunnel | `SHA256:9DdElmeJMqfxnUl1OfTSS/xce6Z96O2eL6F/suxArgg` |
| <a id="k43"></a>K43 | PRO6000 03 → 腾讯云反向隧道 | ssh-ed25519 | gaasd-pro6000-03-tunnel | `SHA256:IY/VzVmeCF6AG43w36icegCwkf70+kQoNI3R5Zrg738` |
| <a id="k44"></a>K44 | PRO6000 04 → 腾讯云反向隧道 | ssh-ed25519 | gaasd-pro6000-04-tunnel | `SHA256:G6y4BL3xzxYNIVULXNKzbpZr4ZNAiTsKIayE0qGc/Es` |
| <a id="k45"></a>K45 | Windows → 腾讯云 4090 反向隧道 | ssh-ed25519 | gaasd-suzhou-rtx4090-relay | `SHA256:n1pfZGQ3QMJq0P9Sa4neETuel2gAyOMji6etVVrhHtI` |
| <a id="k46"></a>K46 | Windows → 腾讯云 5090 反向隧道 | ssh-ed25519 | tsari-windows-relay-192.168.1.111 | `SHA256:UBa6sFsMpFQKpqlkvk3jZeBCGuOOxvBXKm+rMNX+eUY` |
| <a id="k47"></a>K47 | Windows → 腾讯云自身 SSH 反向隧道 | ssh-ed25519 | windows-desktop-relay-2224 | `SHA256:q+cRqE4uHu1pQ/WJsFlHVFPclFK/fVELzj75imzx/qg` |
| <a id="k48"></a>K48 | 幻16 → 腾讯云反向隧道 | ssh-ed25519 | gaasd-huan16-tunnel | `SHA256:N8MiEifj960ijcJAfvxARhyltSZ6KnsFAWjFO26dj0U` |
| <a id="k49"></a>K49 | 现场工控机 → 腾讯云反向隧道 | ssh-ed25519 | gaasd-field-tunnel | `SHA256:douYjh4HmHTxfjADwvGKYRsS9ZgAinP8ZZMOXA1V/Bc` |

### 采集 / 自动化

| 编号 | 名称 | 算法 | 原始注释 | 完整 SHA256 指纹 |
| --- | --- | --- | --- | --- |
| <a id="k50"></a>K50 | A100 → 5090 数据 Demo 受限 rsync | ssh-ed25519 | gaasd-data-demo-a100-peer | `SHA256:waE8vdKHit54zOFmBarK4V22UfCV2MIozxdBkaX2alo` |
| <a id="k51"></a>K51 | A100 → 腾讯云 → 5090 数据 Demo 桥接 | ssh-ed25519 | gaasd-data-demo-a100-relay | `SHA256:Xiz3EfV4il74whSAcCcuHu9dCI0ELg/uq9712h8zobo` |
| <a id="k52"></a>K52 | 腾讯云 → 3060 Ti 状态采集 | ssh-ed25519 | gaasd-fleet-office | `SHA256:vvNsD3ibC3hURS2C9mbz9tb588Xv+CXICVAo99U0Zus` |
| <a id="k53"></a>K53 | 腾讯云 → 4090 状态采集 | ssh-ed25519 | gaasd-fleet-rtx4090 | `SHA256:KqR7TQFLAQNcE/AEgmJAoo4h2VICVrnCrzVPmhZQRHk` |
| <a id="k54"></a>K54 | 腾讯云 → 5090 状态采集 | ssh-ed25519 | gaasd-fleet-rtx5090 | `SHA256:MZwAiTHAN0ziTJ7vDG/Cqj7qp/p9Y0rMdDvYCS70/78` |
| <a id="k55"></a>K55 | 腾讯云 → A100 状态采集 | ssh-ed25519 | gaasd-status-intranet | `SHA256:tANaLSl9e5aRxyr/LUWfdL/TBNqyB21bC5nAm+x28Nc` |
| <a id="k56"></a>K56 | 腾讯云 → PRO6000 01 状态采集 | ssh-ed25519 | gaasd-pro6000-monitor | `SHA256:qEaJQSm/Pa5cQP+jicxTirWVrdhhjvWVILEgbHb6e3c` |
| <a id="k57"></a>K57 | 腾讯云 → PRO6000 02 状态采集 | ssh-ed25519 | gaasd-pro6000-02-monitor | `SHA256:SZTpkcf2XnLEGY+TqvYdzag8DY2LbA07G06U06u+l/U` |
| <a id="k58"></a>K58 | 腾讯云 → PRO6000 03 状态采集 | ssh-ed25519 | gaasd-pro6000-03-monitor | `SHA256:AVf6ruxbZHga7m/O6FUbEmlBYnlu/mX2e/l/1uC3Hl0` |
| <a id="k59"></a>K59 | 腾讯云 → PRO6000 04 状态采集 | ssh-ed25519 | gaasd-pro6000-04-monitor | `SHA256:sdbD/XFmEAtyD5umSxmxxcRXcvh6sTCl1iIp2gCnb9Y` |
| <a id="k60"></a>K60 | 腾讯云 → Windows 状态采集 | ssh-ed25519 | gaasd-fleet-windows | `SHA256:5slHgglhiVHI72PYAXMXksugiiBI3ufvRrXxry0Eae0` |
| <a id="k61"></a>K61 | 训练平台专用转发（22443 / 22445 / 22444） | ssh-ed25519 | gaasd-training-hub-20261029 | `SHA256:2M0cobsGWoYRZrvCBzO0oR0jsQKRdetf9oejSYVU0PY` |

### 仅见出站公钥文件

| 编号 | 名称 | 算法 | 原始注释 | 完整 SHA256 指纹 |
| --- | --- | --- | --- | --- |
| <a id="k08"></a>K08 | 阿里云 Administrator 通用出站 · RSA | ssh-rsa | adamyjl@users.noreply.github.com | `SHA256:AD76DAuR+CG9MaO5k0S9POIDJ4UhBWbVX4Egt8KJKns` |
| <a id="k16"></a>K16 | 现场工控机 sunclouder 出站 · RSA（WGQ 注释） | ssh-rsa | wgq_1035523521@163.com | `SHA256:acKR9ri7PmovQalpLfIP3esr5gaf5FCwlFpd/Su3K6c` |
| <a id="k62"></a>K62 | a100 出站 / gitee-maxiaohan | ssh-ed25519 | gitee-maxiaohan | `SHA256:ZEyVds6Mr/KxMmx7L/F/2HOCAl6rWw015dGzaaJnGds` |
| <a id="k63"></a>K63 | rtx4090 出站 / 2218587825@qq.com | ssh-rsa | 2218587825@qq.com | `SHA256:mFEh+MctWFRlxmFOncwXRBSJ3qL3yokHXgBjwpnRse0` |
| <a id="k64"></a>K64 | rtx4090 出站 / liujinyan@tsari.tsinghua.edu.cn · ssh-ed25519 / kawMUl9y | ssh-ed25519 | liujinyan@tsari.tsinghua.edu.cn | `SHA256:kawMUl9yNVeAim1iK8t84gqwIog2+vf/xc9+ioYQtAw` |
| <a id="k65"></a>K65 | rtx4090 出站 / liujinyan@tsari.tsinghua.edu.cn · ssh-rsa / tsn6/TVc | ssh-rsa | liujinyan@tsari.tsinghua.edu.cn | `SHA256:tsn6/TVc9HipT18cAzX7GZPB6hkncqTccRiM6kvxEy8` |
| <a id="k66"></a>K66 | rtx5090 出站 / 3dea-migration-tsari-to-cxhpc-20261016 | ssh-ed25519 | 3dea-migration-tsari-to-cxhpc-20261016 | `SHA256:xg3BH58VAOQf4UmWvl3QeXtzYjd2Y4u13u4XEaRb5Sk` |
| <a id="k67"></a>K67 | rtx5090 出站 / coopriskedvla-stage2-temporary-20260805 | ssh-ed25519 | coopriskedvla-stage2-temporary-20260805 | `SHA256:ScV7mUIaB1raaonQtoamr64huZ+aAwUMbId6DNtyTWc` |
| <a id="k68"></a>K68 | rtx5090 出站 / p1e-tsari-to-39103-20261014 | ssh-ed25519 | p1e-tsari-to-39103-20261014 | `SHA256:UzN6MtZRWbzjgQGU0Fh9jdLqkwZ2mqn3+95KV2lc9e8` |
| <a id="k69"></a>K69 | rtx5090 出站 / tsari-closed-loop-migration-20261004 | ssh-ed25519 | tsari-closed-loop-migration-20261004 | `SHA256:2QVT3h6FGb3FRgUMYMXb8lkeISYi7eBfhHvpNxoCU1A` |
| <a id="k70"></a>K70 | rtx5090 出站 / tsari-nvme17-readonly-20261010 | ssh-ed25519 | tsari-nvme17-readonly-20261010 | `SHA256:TNrYpDTnYaqUF6PWeveGZhQ+vJIOWmVfxj4VasFoVIA` |
| <a id="k71"></a>K71 | rtx5090 出站 / tsari-to-4090d-full-migration-20260929 | ssh-ed25519 | tsari-to-4090d-full-migration-20260929 | `SHA256:JOIUsCbPmVkFiyduaqNsMMe2Up8MIJ97U4JZuz5f3xQ` |
| <a id="k72"></a>K72 | rtx5090 出站 / tsari-user001-cxhpc-migration-20261017 | ssh-ed25519 | tsari-user001-cxhpc-migration-20261017 | `SHA256:/WhAkfOGTn8FXzMmGd4ZXGNTVOLNigdBnf6uqHTFd6M` |
| <a id="k73"></a>K73 | rtx5090 出站 / user001@tsari-server | ssh-ed25519 | user001@tsari-server | `SHA256:u5GWillHYVoTgyIqSdQF5vJ7zB/guoQGCZaxsKwPB4Q` |
| <a id="k74"></a>K74 | rtx5090 出站 / worldengine-transfer-20260927 | ssh-ed25519 | worldengine-transfer-20260927 | `SHA256:noYoi+2SB4d79qubhykoNmMtmWjDu2noB50Np0cy5g4` |

## 各机器当前入站授权

以下条目全部来自本次实际读取的授权文件。相同账户中的重复指纹合并展示，备注保留重复信息；限制列概括授权行，不替代完整 sshd 配置。

### 清华 · 腾讯云中转服务器

账户：`root`；文件：`/root/.ssh/authorized_keys`。

已读文件为空（0 条公钥授权）；不据此判断密码或其他认证渠道。

账户：`ubuntu`；文件：`/home/ubuntu/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K01](#k01) | LG-NB 维护电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K02](#k02) | adamyjl 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K03](#k03) | MXH_TK16P 笔记本 · RSA（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K05](#k05) | A100 aiusr 通用出站 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K06](#k06) | 3060 Ti tsari 通用出站 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K07](#k07) | 研究院 Windows 中转机通用出站 · Ed25519 | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K09](#k09) | orin 电脑 · Ed25519 | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K10](#k10) | xwb-yin-jump 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K11](#k11) | 1462950802 用户公钥 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K12](#k12) | HYK / houyukun 用户公钥 | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K13](#k13) | zhaokun 用户公钥 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K14](#k14) | fxm0830 用户公钥 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K15](#k15) | WGQ 用户公钥 · Ed25519（2026-12-09） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K17](#k17) | HIL abc 通用出站 · Ed25519 | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K18](#k18) | 幻16 adam 通用出站 · Ed25519 | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K19](#k19) | 幻16接入时提供的第二把公钥 · Ed25519（持有人待确认） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K51](#k51) | A100 → 腾讯云 → 5090 数据 Demo 桥接 | 固定连接云端 127.0.0.1:2223；restrict |
| [K61](#k61) | 训练平台专用转发（22443 / 22445 / 22444） | 限制反向监听 127.0.0.1:22443, 127.0.0.1:22445；允许连接 127.0.0.1:22444；禁止 shell |

账户：`gaasd-office-tunnel`；文件：`/var/lib/gaasd-office-tunnel/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K39](#k39) | 3060 Ti → 腾讯云反向隧道 | 限制反向监听 127.0.0.1:2222, 127.0.0.1:18765；其他限制见 sshd 策略 |

账户：`gaasd-tsari-relay`；文件：`/var/lib/gaasd-tsari-relay/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K46](#k46) | Windows → 腾讯云 5090 反向隧道 | 限制反向监听 127.0.0.1:2223；禁止 shell |

账户：`gaasd-windows-relay`；文件：`/var/lib/gaasd-windows-relay/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K47](#k47) | Windows → 腾讯云自身 SSH 反向隧道 | 限制反向监听 127.0.0.1:2224；禁止 shell |

账户：`gaasd-4090-relay`；文件：`/var/lib/gaasd-4090-relay/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K45](#k45) | Windows → 腾讯云 4090 反向隧道 | 限制反向监听 127.0.0.1:2225；禁止 shell |

账户：`gaasd-pro6000-tunnel`；文件：`/var/lib/gaasd-pro6000-tunnel/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K41](#k41) | PRO6000 01 → 腾讯云反向隧道 | 限制反向监听 127.0.0.1:2226；其他限制见 sshd 策略 |

账户：`gaasd-pro6000-02-tunnel`；文件：`/var/lib/gaasd-pro6000-02-tunnel/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K42](#k42) | PRO6000 02 → 腾讯云反向隧道 | 限制反向监听 127.0.0.1:2227；其他限制见 sshd 策略 |

账户：`gaasd-pro6000-03-tunnel`；文件：`/var/lib/gaasd-pro6000-03-tunnel/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K43](#k43) | PRO6000 03 → 腾讯云反向隧道 | 限制反向监听 127.0.0.1:2228；其他限制见 sshd 策略 |

账户：`gaasd-pro6000-04-tunnel`；文件：`/var/lib/gaasd-pro6000-04-tunnel/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K44](#k44) | PRO6000 04 → 腾讯云反向隧道 | 限制反向监听 127.0.0.1:2229；其他限制见 sshd 策略 |

账户：`gaasd-field-tunnel`；文件：`/var/lib/gaasd-field-tunnel/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K49](#k49) | 现场工控机 → 腾讯云反向隧道 | 限制反向监听 127.0.0.1:2230；其他限制见 sshd 策略 |

账户：`gaasd-hil4090-tunnel`；文件：`/var/lib/gaasd-hil4090-tunnel/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K40](#k40) | HIL 台架 → 腾讯云反向隧道 | 限制反向监听 127.0.0.1:2231；其他限制见 sshd 策略 |

账户：`gaasd-huan16-tunnel`；文件：`/var/lib/gaasd-huan16-tunnel/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K48](#k48) | 幻16 → 腾讯云反向隧道 | 限制反向监听 127.0.0.1:2232；其他限制见 sshd 策略 |

### 清华 · 8×A100

账户：`aiusr`；文件：`/home/aiusr/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K01](#k01) | LG-NB 维护电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束；原文件重复 2 行，未清理 |
| [K02](#k02) | adamyjl 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K04](#k04) | 双清办公室笔记本 / MXH_TK16P · Ed25519 | 授权行无附加限制；仍受 sshd / 账户策略约束；原文件重复 2 行，未清理 |
| [K10](#k10) | xwb-yin-jump 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K20](#k20) | aiusr@user 另一把 Ed25519（区别于 A100 当前出站 RSA） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K21](#k21) | A100 占位邮箱注释公钥（持有人待确认） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K22](#k22) | A100 gaasd 注释公钥（具体来源待确认） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K23](#k23) | 1045772737@qq.com 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K24](#k24) | aicc@DESKTOP-BOFUM5G 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K28](#k28) | gxj@gxj-Dell-G15-5511 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K30](#k30) | mac_to_glm 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K31](#k31) | rmf-automation@ws 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K32](#k32) | wbpan@DESKTOP-M81P0MV 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K36](#k36) | yourname-rmf-aiusr 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K37](#k37) | zhenghaotian 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K38](#k38) | zhenghaotian@LAPTOP-VBIOFNMF 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K55](#k55) | 腾讯云 → A100 状态采集 | 固定状态探针；限来源 10.8.0.0/24；restrict |

### 研究院 · 8×RTX 4090

账户：`centos`；文件：`/home/centos/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K01](#k01) | LG-NB 维护电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K02](#k02) | adamyjl 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K03](#k03) | MXH_TK16P 笔记本 · RSA（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K05](#k05) | A100 aiusr 通用出站 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K11](#k11) | 1462950802 用户公钥 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K13](#k13) | zhaokun 用户公钥 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K27](#k27) | falconlipschitz@gmail.com 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K29](#k29) | ls-laptop 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K34](#k34) | xcls@xcls-Dell-G15-5520 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K35](#k35) | xcls@xcls-Victus-by-HP-15L-Gaming-Desktop-TG02-2xxx 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K53](#k53) | 腾讯云 → 4090 状态采集 | 固定状态采集命令；restrict |

### 研究院 · 8×RTX 5090

账户：`user001`；文件：`/home/user001/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K01](#k01) | LG-NB 维护电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K02](#k02) | adamyjl 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K03](#k03) | MXH_TK16P 笔记本 · RSA（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K05](#k05) | A100 aiusr 通用出站 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K07](#k07) | 研究院 Windows 中转机通用出站 · Ed25519 | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K11](#k11) | 1462950802 用户公钥 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K12](#k12) | HYK / houyukun 用户公钥 | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K25](#k25) | chengh22@mails.tsinghua.edu.cn 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K26](#k26) | codex-gea-migration-20260928 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K33](#k33) | worldengine-migration-4090D-to-tsari-20260928 授权公钥（按注释命名） | restrict（禁止转发、PTY 等；未固定 shell 命令） |
| [K37](#k37) | zhenghaotian 授权公钥（按注释命名） | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K50](#k50) | A100 → 5090 数据 Demo 受限 rsync | 固定 rsync 到 gaasd-data-demo 目录；禁止删除；restrict |
| [K54](#k54) | 腾讯云 → 5090 状态采集 | 固定状态采集命令；restrict |

### 研究院办公室 · Ubuntu 3060 Ti

账户：`tsari`；文件：`/home/tsari/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K01](#k01) | LG-NB 维护电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K02](#k02) | adamyjl 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K52](#k52) | 腾讯云 → 3060 Ti 状态采集 | 固定状态采集命令；restrict |

### 研究院 · Windows 中转机

账户：`tsari`；文件：`C:\ProgramData\ssh\gaasd_tsari_authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K01](#k01) | LG-NB 维护电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K02](#k02) | adamyjl 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K06](#k06) | 3060 Ti tsari 通用出站 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K07](#k07) | 研究院 Windows 中转机通用出站 · Ed25519 | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K11](#k11) | 1462950802 用户公钥 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K60](#k60) | 腾讯云 → Windows 状态采集 | 固定状态采集命令；restrict |

本机 sshd 明确使用上述 ProgramData 专用文件，并通过 `AllowUsers tsari` 限制登录账户；不能只检查 `C:\Users\tsari\.ssh\authorized_keys`。

### 清华办公室 · PRO6000 01

账户：`lenovo`；文件：`/home/lenovo/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K01](#k01) | LG-NB 维护电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K02](#k02) | adamyjl 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K56](#k56) | 腾讯云 → PRO6000 01 状态采集 | 固定状态采集命令；restrict |

### 现场车端工控机

账户：`sunclouder`；文件：`/home/sunclouder/.ssh/authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K01](#k01) | LG-NB 维护电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K14](#k14) | fxm0830 用户公钥 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K15](#k15) | WGQ 用户公钥 · Ed25519（2026-12-09） | 授权行无附加限制；仍受 sshd / 账户策略约束 |

### 阿里云 · Windows 中转服务器

账户：`Administrators (shared)`；文件：`C:\ProgramData\ssh\administrators_authorized_keys`。

| 编号 | 名称 | 授权行限制 / 备注 |
| --- | --- | --- |
| [K01](#k01) | LG-NB 维护电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K02](#k02) | adamyjl 电脑 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K04](#k04) | 双清办公室笔记本 / MXH_TK16P · Ed25519 | 授权行无附加限制；仍受 sshd / 账户策略约束 |
| [K05](#k05) | A100 aiusr 通用出站 · RSA | 授权行无附加限制；仍受 sshd / 账户策略约束 |

sshd 的 `Match Group administrators` 使用上述组共用文件，适用于 Administrator。它不是普通用户默认的 `.ssh/authorized_keys`；本次该用户目录下的默认授权文件不存在。

## 各机器已见出站公钥文件

只登记实际读取到的公共文件。未遍历全部应用目录，不读取没有 `.pub` 配套文件的私钥来反推公钥。源端未见公钥文件不影响腾讯云已实际读取到的隧道授权记录。

| 机器 | 文件所属账户 / 服务 | 公钥文件 | 编号及名称 |
| --- | --- | --- | --- |
| 清华 · 腾讯云中转服务器 | `gaasd-analytics` | `/etc/gaasd-analytics/fleet-ssh/rtx5090_ed25519.pub` | [K54](#k54) 腾讯云 → 5090 状态采集 |
| 清华 · 腾讯云中转服务器 | `gaasd-analytics` | `/etc/gaasd-analytics/fleet-ssh/pro6000-03_ed25519.pub` | [K58](#k58) 腾讯云 → PRO6000 03 状态采集 |
| 清华 · 腾讯云中转服务器 | `gaasd-analytics` | `/etc/gaasd-analytics/fleet-ssh/pro6000-02_ed25519.pub` | [K57](#k57) 腾讯云 → PRO6000 02 状态采集 |
| 清华 · 腾讯云中转服务器 | `gaasd-analytics` | `/etc/gaasd-analytics/fleet-ssh/windows_ed25519.pub` | [K60](#k60) 腾讯云 → Windows 状态采集 |
| 清华 · 腾讯云中转服务器 | `gaasd-analytics` | `/etc/gaasd-analytics/fleet-ssh/rtx4090_ed25519.pub` | [K53](#k53) 腾讯云 → 4090 状态采集 |
| 清华 · 腾讯云中转服务器 | `gaasd-analytics` | `/etc/gaasd-analytics/fleet-ssh/pro6000_ed25519.pub` | [K56](#k56) 腾讯云 → PRO6000 01 状态采集 |
| 清华 · 腾讯云中转服务器 | `gaasd-analytics` | `/etc/gaasd-analytics/fleet-ssh/office_ed25519.pub` | [K52](#k52) 腾讯云 → 3060 Ti 状态采集 |
| 清华 · 腾讯云中转服务器 | `gaasd-analytics` | `/etc/gaasd-analytics/fleet-ssh/pro6000-04_ed25519.pub` | [K59](#k59) 腾讯云 → PRO6000 04 状态采集 |
| 清华 · 8×A100 | `aiusr` | `/home/aiusr/.ssh/id_rsa.pub` | [K05](#k05) A100 aiusr 通用出站 · RSA |
| 清华 · 8×A100 | `aiusr` | `/home/aiusr/.ssh/id_ed25519_gitee.pub` | [K62](#k62) a100 出站 / gitee-maxiaohan |
| 研究院 · 8×RTX 4090 | `centos` | `/home/centos/.ssh/id_rsa.pub` | [K65](#k65) rtx4090 出站 / liujinyan@tsari.tsinghua.edu.cn · ssh-rsa / tsn6/TVc |
| 研究院 · 8×RTX 4090 | `centos` | `/home/centos/.ssh/id_rsa_gkj.pub.pub` | [K63](#k63) rtx4090 出站 / 2218587825@qq.com |
| 研究院 · 8×RTX 4090 | `centos` | `/home/centos/.ssh/id_ed25519_gitee.pub` | [K64](#k64) rtx4090 出站 / liujinyan@tsari.tsinghua.edu.cn · ssh-ed25519 / kawMUl9y |
| 研究院 · 8×RTX 5090 | `user001` | `/home/user001/.ssh/worldengine_cxhpc_transfer_ed25519.pub` | [K74](#k74) rtx5090 出站 / worldengine-transfer-20260927 |
| 研究院 · 8×RTX 5090 | `user001` | `/home/user001/.ssh/tsari_to_4090d_full_migration_ed25519.pub` | [K71](#k71) rtx5090 出站 / tsari-to-4090d-full-migration-20260929 |
| 研究院 · 8×RTX 5090 | `user001` | `/home/user001/.ssh/id_ed25519.pub` | [K73](#k73) rtx5090 出站 / user001@tsari-server |
| 研究院 · 8×RTX 5090 | `user001` | `/home/user001/.ssh/tsari_nvme17_readonly_v1_ed25519.pub` | [K70](#k70) rtx5090 出站 / tsari-nvme17-readonly-20261010 |
| 研究院 · 8×RTX 5090 | `user001` | `/home/user001/.ssh/tsari_to_4090d_closed_loop_ed25519.pub` | [K69](#k69) rtx5090 出站 / tsari-closed-loop-migration-20261004 |
| 研究院 · 8×RTX 5090 | `user001` | `/home/user001/.ssh/id_ed25519_cxhpc_pull.pub` | [K72](#k72) rtx5090 出站 / tsari-user001-cxhpc-migration-20261017 |
| 研究院 · 8×RTX 5090 | `user001` | `/home/user001/.ssh/p1e_tsari_to_39103_ed25519.pub` | [K68](#k68) rtx5090 出站 / p1e-tsari-to-39103-20261014 |
| 研究院 · 8×RTX 5090 | `user001` | `/home/user001/.ssh/coopriskedvla_stage2_transfer_ed25519.pub` | [K67](#k67) rtx5090 出站 / coopriskedvla-stage2-temporary-20260805 |
| 研究院 · 8×RTX 5090 | `user001` | `/home/user001/.ssh/id_ed25519_cxhpc_3dea_migration.pub` | [K66](#k66) rtx5090 出站 / 3dea-migration-tsari-to-cxhpc-20261016 |
| 研究院办公室 · Ubuntu 3060 Ti | `tsari` | `/home/tsari/.ssh/id_rsa.pub` | [K06](#k06) 3060 Ti tsari 通用出站 · RSA |
| 研究院 · Windows 中转机 | `tsari` | `C:\Users\tsari\.ssh\id_ed25519.pub` | [K07](#k07) 研究院 Windows 中转机通用出站 · Ed25519 |
| 现场车端工控机 | `sunclouder` | `/home/sunclouder/.ssh/id_rsa.pub` | [K16](#k16) 现场工控机 sunclouder 出站 · RSA（WGQ 注释） |
| 阿里云 · Windows 中转服务器 | `Administrator` | `C:\Users\Administrator\.ssh\id_rsa.pub` | [K08](#k08) 阿里云 Administrator 通用出站 · RSA |
| LG-NB 本机（客户端补充） | `LG-NB` | `C:\Users\LG-NB\.ssh\id_rsa.pub` | [K01](#k01) LG-NB 维护电脑 · RSA |

4090 上的 `id_rsa_gkj.pub` 未解析出有效的 OpenSSH 公钥行，不计入清单；`id_rsa_gkj.pub.pub` 中的有效公钥已单独登记。没有复制或发布该异常文件的内容。

## 无法实时读取的机器与历史线索

以下内容是**历史配置线索或云端现存证据**，不是当前目标机器授权清单。当前不同公钥数量统一为“未知”；恢复连接后须重新读取，不能把预期名单填成实测。

| 机器 | 历史线索（不保证完整） | 历史关联公钥编号（待复核） | 本次仍在腾讯云验证到的出站 / 隧道授权 |
| --- | --- | --- | --- |
| 清华办公室 · PRO6000 02 | LG、adamyjl 的 RSA 曾于 2026-10-31 配置；独立监控身份已配置 | [K01](#k01)、[K02](#k02)、[K57](#k57) | [K42](#k42) |
| 清华办公室 · PRO6000 03 | 同上 | [K01](#k01)、[K02](#k02)、[K58](#k58) | [K43](#k43) |
| 清华办公室 · PRO6000 04 | 同上 | [K01](#k01)、[K02](#k02)、[K59](#k59) | [K44](#k44) |
| RTX 4090 HIL 台架 | 此前已配置 LG 登录；本次腾讯云仍保留 HIL 通用出站和隧道授权 | [K01](#k01) | [K17](#k17)、[K40](#k40) |
| 幻16笔记本 | 此前已配置 LG 和用户提供的第二把 Ed25519；本次腾讯云仍保留幻16通用出站和隧道授权 | [K01](#k01)、[K19](#k19) | [K18](#k18)、[K48](#k48) |
| PPU 内网跳板 | 此前记录已验证 LG、阿里云；双清笔记本、A100 曾要求加入，本次未读到目标文件 | [K01](#k01)、[K08](#k08)、[K04](#k04)、[K05](#k05) | — |
| 16×PPU 计算服务器 | 同上；依赖前级 VPN / PPU 跳板 | [K01](#k01)、[K08](#k08)、[K04](#k04)、[K05](#k05) | — |

PRO6000 历史依据：[四机接入记录](pro6000-four-20261031.md)；HIL / 幻16：[2026-12-02 中转汇总](relay-updates-20261202.md)；PPU：[运维说明](../ops/ppu-monitor/README.md)及此前用户明确要求的授权操作。历史线索没有纳入本次已读授权数量。

## 权限边界、重复记录与待补项

| 机器 | 未核验的其他账户 | 原因 |
| --- | --- | --- |
| 清华 · 8×A100 | `hej`、`lizz`、`root`、`songy`、`srb`、`thicv`、`user`、`yinjl`、`zhangchuang`、`zhengc`、`zht` | 当前登录账户不能读取；不计为 0 把 |
| 研究院 · 8×RTX 4090 | `root` | 当前登录账户不能读取；不计为 0 把 |
| 研究院 · 8×RTX 5090 | `root`、`user`、`user002`、`user003`、`xding`、`yli`、`zlzhang` | 当前登录账户不能读取；不计为 0 把 |
| 研究院办公室 · Ubuntu 3060 Ti | `gaasd-office-tunnel`、`root` | 当前登录账户不能读取；不计为 0 把 |
| 清华办公室 · PRO6000 01 | `gaasd-pro6000-tunnel`、`root` | 当前登录账户不能读取；不计为 0 把 |
| 现场车端工控机 | `gaasd-field-tunnel`、`root` | 当前登录账户不能读取；不计为 0 把 |

- A100 `aiusr` 中 [K01](#k01) LG-NB 维护电脑 · RSA 和 [K04](#k04) 双清办公室笔记本 / MXH_TK16P · Ed25519 各重复 2 行。本次按指纹去重统计，没有自动删除。
- `aiusr@user` 注释对应至少两把不同公钥：[K20](#k20)、[K05](#k05)；`22748@MXH_TK16P` 的 RSA 与 Ed25519 也是不同身份：[K03](#k03)、[K04](#k04)。不得按注释合并。
- `wgq_1035523521@163.com` 同样对应本次用户提供的 Ed25519 与工控机本地 RSA：[K15](#k15)、[K16](#k16)。
- PRO6000 02～04、HIL、幻16：本次中转入口不可达，备用 ZeroTier SSH 也超时；只能确认腾讯云侧已有对应隧道公钥。
- PPU 两台：需 VPN 内跳板链路恢复后补读。阿里云 SSH 本身已通过 A100 出口访问并读取授权。
- 无法通过原注释确定自然人归属的公钥维持“按注释命名 / 待确认”；不推断持有人，不自动撤销。
- Linux 非 root 采集未能完整审计 sshd 的所有 Match / CA / AuthorizedKeysCommand 规则；此表以实际读取的主要账户授权文件为准。Windows 的授权文件路径已与 sshd 配置核对；腾讯云已读取 sshd 有效公钥文件配置。

## 后续维护

新增或移除授权时，先计算 SHA256 指纹，在统一命名表找已有编号；新增身份追加编号，再更新涉及机器的授权表与采集日期。再次读到同一把公钥的新注释时，保留原编号并补充别名。不要把离线机器的历史线索直接改成“已验证”。

```sh
# 在持有对应公钥文件的机器上核对指纹（不需要私钥）
ssh-keygen -lf ~/.ssh/id_rsa.pub -E sha256
# 支持其他算法时只更换公钥文件名，例如 id_ed25519.pub
```

完整连接命令、端口和依赖见 [SSH 中转入口](ssh-relays.md)与[统一运维说明](../ops/ssh-relays/README.md)。本次文档提交不会执行服务器部署或修改任何授权。
