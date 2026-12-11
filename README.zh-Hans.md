<div align="center">

# 中兴家用路由器

**A first-class Home Assistant integration for ZTE home Wi-Fi routers**<br>
**中兴家用路由器 · Home Assistant 深度集成**

*Local-first · No cloud · No MQTT · No firmware modification*

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.10%2B-41BDF5.svg)](https://www.home-assistant.io/)
[![Version](https://img.shields.io/github/v/release/MarcPolaris/ZTE-Home-Router)](https://github.com/MarcPolaris/ZTE-Home-Router/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=MarcPolaris&repository=ZTE-Home-Router&category=integration)

**简体中文** | [English](README.md)
</div>


---

让一台中兴家用路由器在 Home Assistant 里成为功能完备的设备：每个连网终端变成跟踪实体，每个射频和 SSID 变成开关，WAN / Wi-Fi 健康状况变成传感器。全程走局域网，不经过云端，不搭 MQTT 桥，也不改路由器固件。

协议逆向自中兴 Vue Web 管理界面的 `?_type=...&_tag=...` 接口。已在 **ZTE 巡天 BE5100 Pro+（ZXSLC SR7110）** 和 **ZTE 晴天 BE5100 Pro+（ZXSLC SR7115）**、固件 **V1.0.0.4B8.8000**（Mesh 主机 + 从机）上实测通过。

## 目录

| <div align="center">章节</div> | <div align="center">内容</div> |
| :-- | :-- |
| [适用范围与支持机型](#适用范围与支持机型) | 已实测硬件，以及如何测试自己的机型 |
| [架构](#架构) | 从路由器接口到 HA 实体的数据流 |
| [亮点](#亮点) | 这个集成能做什么 |
| [实体清单](#实体清单) | 13 开关 · 57 传感器 · 1 按钮 · 每终端跟踪实体 |
| [安装](#安装) | HACS 或手动安装 |
| [配置](#配置) | 连接参数与轮询间隔 |
| [自动化示例](#自动化示例) | 开箱即用的 YAML 片段 |
| [工作原理与注意事项](#工作原理与注意事项) | 会话抢占、表单提交等内部机制 |
| [常见问题](#常见问题) | 常见现象与处理办法 |

## 架构

```mermaid
flowchart LR
    R["中兴路由器<br/>Vue Web 接口"] -->|"登录 · CSRF · 抢占"| C["zte_client.py"]
    C -->|"5 秒状态 · 30 秒全量"| D["DataUpdateCoordinator"]
    D --> S["57 个传感器"]
    D --> W["13 个开关"]
    D --> T["设备跟踪实体"]
    D --> B["1 个按钮"]
    S --> HA["Home Assistant"]
    W --> HA
    T --> HA
    B --> HA
    style R fill:#e8f4fd,stroke:#41BDF5
    style C fill:#e8f4fd,stroke:#41BDF5
    style D fill:#e8f4fd,stroke:#41BDF5
    style HA fill:#e8f4fd,stroke:#41BDF5
```

> 所有通信仅发生在局域网内；集成访问的是路由器自带 Web 管理界面——和浏览器、中兴 App 用的是同一批接口。

## 亮点

| | |
| :--: | :--: |
| **📍 靠谱的在网状态** | 每个 LAN / Wi-Fi 终端一个 `device_tracker`，显示名优先使用你在路由器/中兴智慧生活 App 里设置的备注名（离线也不丢），属性含 IP、主机名、接入方式、频段、RSSI、是否访客、上级 Mesh 节点和上下行流量。 |
| **🎛 完整的 Wi-Fi 控制** | 双频合一、MLO、分频开关、隐藏 SSID、访客网络，以及 Wi-Fi 5 兼容网络（总开关 + 分频）。 |
| **⚡ 两档轮询** | Wi-Fi / WAN 状态 5 秒一次，设备列表与拓扑 30 秒一次，两档都可调。 |
| **🔕 随时零打扰** | *暂停轮询* 是纯本地开关，打开后完全停止访问路由器，不会和你的浏览器抢管理会话。 |

## 适用范围与支持机型

> **适用范围**：本集成针对中兴**家用 Wi-Fi 路由器**，理论上支持所有**双频 / Wi-Fi 6 / Wi-Fi 7 消费级路由**，如问天 BE7200 MAX、问天 BE7200 Pro+、晴天 BE5100、巡天 BE5100、巡天 BE3600 Pro、巡天 BE3600 Pro 青云版、AX5400 Pro+、巡天 AX3000 Pro+、巡天 AX3000、晴天 AX3000 等（已实测机型见下表），其他机型**需自行测试**。
>

**✅ 已实测**

| <div align="center">机型</div> | <div align="center">型号</div> | <div align="center">固件</div> | <div align="center">Mesh 从机</div> | <div align="center">Mesh 主机</div> |
| :-- | :-- | :-- | :--: | :--: |
| 巡天 BE5100 Pro+ | ZXSLC SR7110 | V1.0.0.4B8.8000 | ✅ | — |
| 晴天 BE5100 Pro+ | ZXSLC SR7115 | V1.0.0.4B8.8000 | — | ✅ |
| 问天 BE6800 Pro+ | ZXSLC SR7310 | V1.0.0.4B8.8000 | — | ✅ |

> 问天 BE6800 Pro+ 由用户通过 [issue #1](https://github.com/MarcPolaris/ZTE-Home-Router/issues/1) 反馈实测。

**🧪 理论支持，待验证**：问天 BE7200 MAX · 问天 BE7200 Pro+ · 晴天 BE5100 · 巡天 BE5100 · 巡天 BE3600 Pro · 巡天 BE3600 Pro 青云版 · AX5400 Pro+ · 巡天 AX3000 Pro+ · 巡天 AX3000 · 晴天 AX3000

判断标准很简单：只要路由器管理页面是 Vue 架构、接口形如 `?_type=vueData|hiddenData|vuejsonData&_tag=...`，基本都能用（2022 年之后的 Wi-Fi 6 / Wi-Fi 7 机型大多如此）。部分功能会按机型自动降级——例如 MU-MIMO 开关只在路由器提供 Wi-Fi 7 高级特性接口时才创建。**测过能用欢迎[提 issue](https://github.com/MarcPolaris/ZTE-Home-Router/issues)告诉我型号，我把表补上。**

## 实体清单

### 开关（13 个）

| <div align="center">开关</div> | <div align="center">对应字段</div> | <div align="center">说明</div> |
| :-- | :-- | :-- |
| Wi-Fi 双频合一 | `DualBandSync` | 2.4 / 5GHz 合并为同一 SSID |
| Wi-Fi 频段聚合 (MLO) | `MLOEnable` | Wi-Fi 7 多链路聚合；与双频合一**互斥** |
| 2.4GHz Wi-Fi / 5GHz Wi-Fi | `AP1` / `AP5` 的 `Enable` | 主网络射频开关 |
| 隐藏 2.4GHz / 5GHz SSID | `ESSIDHideEnable` | |
| 访客 2.4GHz / 5GHz Wi-Fi | 访客 `Enable` | |
| Wi-Fi 5 兼容网络 | `ForceWiFi` | 兼容网络**总开关** |
| Wi-Fi 5 兼容网络 2.4GHz / 5GHz | `AP3` / `AP7` 的 `Enable` | 分频开关，与总开关相互独立 |
| MU-MIMO | Wi-Fi 7 高级特性 | 仅当接口存在时创建 |
| 暂停轮询 | 纯本地 | 停止全部轮询，实体保持最后状态 |

> **兼容网络的显示逻辑**：路由器页面上是「1 个总开关 + 2 个频段开关」，三者互相独立。固件有个特性：总开关关掉后，两个频段的 `Enable` 在底层仍是开的（只是不广播 SSID），重新打开总开关即原样恢复。为避免 HA 里出现「总开关关了、频段还显示开」的误导，两个频段开关显示的是**生效状态**（总开关开 **且** 该频段开）：总开关关闭时频段开关显示为关；此时打开任一频段会自动把总开关一起打开；总开关打开时若两个频段都关着，会自动把两个频段一起打开。

### 传感器（57 个）

| <div align="center">分组</div> | <div align="center">实体</div> |
| :-- | :-- |
| **系统** | 运行时间 · 工作模式 · Mesh 组网 · 指示灯 · 自动重启 · 连接设备数 · 接入设备总数 |
| **WAN** | 连接状态 · 连接类型 · IP 地址 · 网关 · MAC · DNS 服务器 · 连接时长 · 双 WAN · IPv6 状态 / 地址 / LLA / 网关 · **实时上行 / 下行速率** · **协商速率** |
| **主 Wi-Fi** | 2.4GHz SSID + 状态 + 信道 + 理论速率 · 5GHz SSID + 状态 + 信道 + 理论速率 · Wi-Fi 频段优选 |
| **访客 Wi-Fi** | 访客 2.4GHz SSID + 状态 · 访客 5GHz SSID + 状态 |
| **兼容网络** | Wi-Fi 5 兼容网络 2.4GHz / 5GHz 名称 |
| **定时** | Wi-Fi 定时关闭 · 定时关闭时段（只读） |
| **流量统计** | 总接收流量 · 总发送流量 |
| **Mesh 漫游** | 漫游阈值 2.4GHz / 5GHz（dBm）· 老旧设备漫游 |
| **网络服务** | DMZ 主机 · DDNS 状态 · 智能 QoS · 端口转发规则数 · 家长控制设备数 |
| **诊断** | 设备型号 · 软件版本 · 硬件版本 · 制造商 · 序列号 · 固件发布日期 · NTP 同步 · 路由器本地时间 |

> `Wi-Fi 定时关闭` 该固件只提供读写接口 `vue_internet_advanced_rftimer_data`（hiddenData），当前做成了**只读传感器**；`Wi-Fi 中继`（`wlan_link_data`）与 `Preamble Puncturing` 在下发的固件里没有可用写接口，故未做成开关。

### 按钮（1 个）

| <div align="center">按钮</div> | <div align="center">动作</div> |
| :-- | :-- |
| 重启路由器 | 重启路由器 |

### 设备跟踪（每个终端一个）

`在家` / `离家`，属性含 `mac`、`ip`、`hostname`、`connection_type`（LAN / 2.4GHz / 5GHz）、`interface`、`band`、`rssi`、`is_guest`、`parent_device`（上级 Mesh 节点）、`device_type`、`rx_bytes`、`tx_bytes`，以及来自 App 端客户端表（`vue_client_data`）的：`alias`（在中兴智慧生活 App 里设置的备注名）、`ipv6` / `ipv6_gua`、`iface_type`、`last_connection`、`up_rate` / `down_rate`（实时速率）。

- **显示名优先级**：路由器备注名（DevName）> App 备注（AliasName）> 设备自报主机名（HostName）。接口偶发取不到名称时沿用最近一次有效名称，不会被 `unknown` 覆盖；改名与清空备注即时生效。
- **Mesh 组网**：跟踪实体仅由主路由（controller）创建，通过 topology 接口自动识别，单路由使用不受影响；从属路由（agent）不再重复创建，其接入设备统一在主路由的「接入设备」组下查看。
- 跟踪实体默认启用，新设备接入即可见。

## 安装

**HACS（推荐）**

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=MarcPolaris&repository=ZTE-Home-Router&category=integration)

1. HACS → 右上角 ⋮ → **自定义存储库** → 填入 `https://github.com/MarcPolaris/ZTE-Home-Router`，类别选 **集成**。
2. 搜索 **ZTE Home Router** 并安装。
3. 重启 Home Assistant。

**手动安装**

将 `custom_components/zte_home_router` 复制到 HA 的 `config/custom_components/` 目录并重启。

> **从 v1.x 升级（破坏性变更）**：集成标识由 `zte_router_hass` 改为 `zte_home_router`。v1.x 的配置条目和实体不会自动迁移——请先删除旧版集成，安装 v2.0.0 后重新添加路由器。引用旧实体的自动化、区域、设备名需要重新指向。日志标签变为 `zte_home_router`。

## 配置

**设置 → 设备与服务 → 添加集成 → ZTE Home Router**

| <div align="center">配置项</div> | <div align="center">默认值</div> | <div align="center">说明</div> |
| :-- | :-- | :-- |
| 主机地址 | `192.168.2.1` | 路由器 IP |
| 用户名 | `admin` | Web 管理用户名 |
| 密码 | `admin` | Web 管理密码 |
| 设备名称 | *型号 + IP* | 留空则自动生成 |

配置完成后可在集成的 **配置** 中调整轮询：

| <div align="center">选项</div> | <div align="center">默认值</div> | <div align="center">范围</div> | <div align="center">刷新内容</div> |
| :-- | :-- | :-- | :-- |
| 状态刷新间隔 | 5 秒 | 3–600 秒 | Wi-Fi、WAN、MU-MIMO、终端详情（实时速率 / IPv6）——在路由器 Web 界面或手机 App 上改的状态，几秒内同步到 HA |
| 完整刷新间隔 | 30 秒 | — | 设备列表、Mesh 拓扑、指示灯 / 自动重启、Mesh 漫游阈值、DMZ / DDNS / QoS / NTP 状态 |

所有实体都挂在配置流程中注册的同一个设备下（唯一 ID = 路由器序列号），集成自带品牌图标，设备卡片显示 ZTE 标志。

## 自动化示例

夜里关访客 Wi-Fi，早上再开：

```yaml
automation:
  - alias: "路由器：夜间关闭访客 Wi-Fi"
    triggers:
      - trigger: time
        at: "23:30:00"
    actions:
      - action: switch.turn_off
        target:
          entity_id: switch.guest_wifi_2g
```

连网设备数异常时提醒（有新设备涌入）：

```yaml
automation:
  - alias: "路由器：连接设备数过多"
    triggers:
      - trigger: numeric_state
        entity_id: sensor.connected_devices
        above: 20
    actions:
      - action: notify.persistent_notification
        data:
          message: >-
            当前有 {{ states('sensor.connected_devices') }}
            台设备连接路由器。
```

打开路由器 Web 界面之前先让出管理会话：

```yaml
script:
  router_maintenance:
    alias: "路由器：暂停轮询 10 分钟"
    sequence:
      - action: switch.turn_on
        target:
          entity_id: switch.pause_tracker
      - delay: "00:10:00"
      - action: switch.turn_off
        target:
          entity_id: switch.pause_tracker
```

> 实体 ID 取决于你的设备名称，请到 **开发者工具 → 状态** 里核对真实值。

## 工作原理与注意事项

| <div align="center">主题</div> | <div align="center">说明</div> |
| :-- | :-- |
| **管理员会话抢占** | 中兴路由器允许的并发管理会话很少。会话占满时，集成会自动**踢掉最旧的会话**完成登录——这可能导致已登录路由器的浏览器标签页被登出。介意就用*暂停轮询*。 |
| **开关会提交完整表单** | 切换任意主 Wi-Fi 开关都会重新提交整个 Wi-Fi 配置（SSID、加密、功率等）。请勿同时在 Web 界面和 HA 里改 Wi-Fi 设置。 |
| **`-1452`「页面过期」是正常的** | 对射频重启类变更，该固件**先写入新配置、再返回 `-1452`**（射频重启让页面会话失效）。集成因此会回读真实状态，只要生效就判定为成功。 |
| **双频合一的权威数据源** | 双频合一与 MLO 读的是 `dualband_lua`——Web 界面同款接口。`wifi_advancedssid_data` 里同名字段是过期副本，直接忽略。 |
| **MLO 与双频合一互斥** | 固件行为：打开 MLO 会自动关闭双频合一（Web 界面同样如此）。 |
| **兼容网络** | 总开关 `ForceWiFi` 与分频 `Enable`（AP3 / AP7）相互独立，分频开关显示生效状态，详见上方开关表。 |
| **重启** | `POST ?_type=vueData&_tag=vue_derestart_data`，`IF_ACTION=Restart`——与 Web 界面完全同一调用。路由器会立刻重启，HTTP 响应经常被截断或根本收不到，因此集成以「路由器从网络上消失」作为成功判据，只有确认掉线才返回成功。 |
| **隐私** | 所有通信仅发生在局域网内。固件不提供 HTTPS，集成走 HTTP 明文，因此建议只在可信托管的家庭网络里使用。凭据只由 Home Assistant 存储，不会发送到任何其他地方。 |

## 常见问题

| <div align="center">现象</div> | <div align="center">原因</div> | <div align="center">处理</div> |
| :-- | :-- | :-- |
| 实体偶尔显示*不可用* | 某一轮轮询失败（会话被 Web 界面或手机 App 占用） | 把状态刷新间隔调到 10–30 秒，或用网页端时打开*暂停轮询* |
| 开关操作报 `-1452` | 会话 / 页面过期，或射频重启让写操作后失效 | 重试一次即可（集成会回读校验）；持续失败就先暂停轮询再操作 |
| 浏览器里的管理页面总被登出 | 管理员会话抢占 | 打开路由器界面前先打开*暂停轮询* |
| Wi-Fi 设置会被改回去 | HA 和 Web 界面两个写入方 | 同一时间只在一个地方改 Wi-Fi |
| 没有 MU-MIMO 开关 | 路由器未提供 Wi-Fi 7 高级特性接口 | 属正常情况，并非所有机型都有 |
| 部分离线设备显示 `unknown` | 设备从未上报主机名（如手机的随机 MAC 地址）且没设置过备注名，三样全空 | 上线后自动显示主机名；在路由器或 App 里设置备注名即可固定显示 |

<details>
<summary><b>协议要点（供开发者参考）</b></summary>

客户端 `zte_client.py` 实现了逆向出的完整协议：

1. `GET /?_type=loginsceneData&_tag=login_token_json` → 获取 `logintoken` + `_sessionToken`。
2. `POST /?_type=loginData&_tag=login_entry`，`Password = sha256(密码 + logintoken)`。
3. 若返回 `loginErrType == e_exceed_max_user_preempt`：执行 `preempt_cancel` + `login_preempt` 抢占登录。
4. 每个响应的 `X_XSRF_TOKEN` 头会轮换 CSRF token；所有写操作 POST 必须在 body 中携带最新 token 作为 `_sessionTOKEN`，否则返回 `-1452`。
5. 数据接口：`?_type=vueData|hiddenData|vuejsonData&_tag=<tag>`，返回 XML（`ParaName` / `ParaValue` 对）或 JSON。
6. Wi-Fi 密码读写：`IF_ACTION=GetPassword` 取回密文（AES-256-CBC 解密，key=`sha256(token)`，iv=`sha256(reverse(token))[:16]`）；写入时用随机密钥 AES 加密 + RSA 加密密钥（`encode` 字段）。
7. 配置写入走 UI 提交通道 `wiazrdAuthor_data`（前端拼写如此）：AP1 字段**不带数字后缀**，AP5 用 `5` 后缀，密码字段用哨兵值 `false` 表示"不变"。

</details>

## 调试日志

```yaml
logger:
  logs:
    custom_components.zte_home_router: debug
```

## 致谢与免责

- 灵感来自 [juacas/zte_tracker](https://github.com/juacas/zte_tracker)（中兴路由器设备跟踪）。本项目最初只是想在其基础上补上 Wi-Fi 控制与 WAN 监控。
- 感谢 [jero7me](https://github.com/jero7me) 及所有在 [issue](https://github.com/MarcPolaris/ZTE-Home-Router/issues) 里反馈实测机型的朋友——支持机型表就是靠大家补起来的。
- 5G CPE 用户请看 [Kajkac/ZTE-MC-Home-assistant-repo](https://github.com/Kajkac/ZTE-MC-Home-assistant-repo)。
- 本项目为非官方项目，与中兴通讯无关，也未获其背书；商标归各自所有者所有，不提供官方支持。
- 协议未公开，固件升级后可能失效；管理员会话抢占可能导致其他登录掉线，HA 与 Web 界面同时改设置也可能互相覆盖。请自行备份路由器配置，使用风险自负。

---

## 许可

[MIT](LICENSE)
