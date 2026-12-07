## 修复

- **HA 2026.12 实体名翻译全部失效**：HA 2026.12 起，实体名翻译的查找键改为 `component.{域}.entity.{平台}.{键}.name`，值必须是 `{"name": ...}` 对象。旧的字符串格式静默失效，所有实体都回退到硬编码名称。203 个翻译键已全部转为新格式。
- **无硬编码名的实体显示成「路由器」**：翻译失效时，像「暂停轮询」这种只在翻译文件里有名字的实体会退回设备名。
- **密码回读可能解出乱码**：`_post` 内部重登重试后，GetPassword 仍使用旧 token 解密。现在改用请求实际使用的 token，并对解出的明文做合法性校验，异常时抛错，不会把垃圾数据写回路由器。
- **凭据失效后无限重试**：改为抛 `ConfigEntryAuthFailed` 并进入重新认证流程（新增 reauth 步骤），不再是每 30 秒静默重试一次。
- **HTTP 会话泄漏**：卸载集成、配置校验失败时未关闭 Session，现已释放。
- **英文界面显示中文实体名**：实体描述里的硬编码 `name=` 会盖住 `translation_key`，已全部移除；补齐 `strings.json` 缺失的 16 个传感器翻译键。

## 清理

- 移除重复的流量传感器 `wan_rx_bytes` / `wan_tx_bytes`——它们和 `total_rx` / `total_tx` 读的是**同一个字段**，数值完全一样。每台路由器少 2 个实体。
- 停止轮询 `vue_internet_ethport_data`：返回的网口数据没有任何实体消费，每轮白打一次请求。全量轮询从 21 个接口降到 20 个。
- Mesh 主从判定改为只比对 IP：配置里填域名时，不再静默跳过设备跟踪器。
- 运行时间的启动时刻截断到分钟，recorder 不再每轮写一行。
- 连接设备数传感器的属性只列在线设备，和数值对得上。
- 开关提交加 per-entity 锁，连续点击不再互相覆盖。
- 重启按钮补上 `ButtonDeviceClass.RESTART`。
- 清除无效的 `_attr_unique_id`、未使用的常量与 import。
- README 补充说明：本集成只支持 HTTP（明文），建议仅在可信网络内使用。

## ⚠️ 升级注意

以下实体已移除，如果仪表盘或自动化里引用过，请改用对应实体（数值完全相同）：

| 已移除 | 替换为 |
|---|---|
| `sensor.*_wan_rx_bytes` | `sensor.*_total_rx` |
| `sensor.*_wan_tx_bytes` | `sensor.*_total_tx` |

---

## Bug Fixes

- **Entity name translations broke on HA 2026.12**: since 2026.12 the lookup key ends in `.name` and the value must be a `{"name": ...}` object. The old string format silently stopped working, so every entity fell back to its hardcoded name. All 203 translation keys are converted.
- **Entities without a hardcoded name showed the device name** ("路由器"): e.g. the pause switch, which only has a translated name.
- **Password readback could return garbage**: after `_post` re-logged in and retried, GetPassword still decrypted with the stale token. It now uses the token the request actually used and validates the decrypted text, raising instead of writing junk back to the router.
- **Endless retries after credentials stopped working**: now raises `ConfigEntryAuthFailed` and starts the new reauth flow instead of retrying quietly every 30 seconds.
- **HTTP session leak** on unload and on failed config validation: the session is now closed.
- **Chinese entity names in the English UI**: hardcoded `name=` on entity descriptions overrode `translation_key`; removed everywhere. Also added the 16 sensor keys missing from `strings.json`.

## Chores

- Removed the duplicate `wan_rx_bytes` / `wan_tx_bytes` sensors — they read the **same field** as `total_rx` / `total_tx`. Two fewer entities per router.
- Stopped polling `vue_internet_ethport_data`: nothing consumed the port payload. Full poll is down from 21 endpoints to 20.
- Mesh controller detection now compares IPs only; a hostname entry no longer silently skips device trackers.
- Uptime boot time truncated to the minute, so the recorder no longer gets a row every poll.
- The connected-devices sensor attributes now only list active clients, matching the count.
- Per-entity lock on switch submissions; rapid clicks no longer overwrite each other.
- Reboot button now carries `ButtonDeviceClass.RESTART`.
- Dropped the dead `_attr_unique_id`, unused constants and imports.
- README: note that the integration is plain HTTP only and should be used on a trusted network.

## ⚠️ Upgrade note

The entities below were removed. Replace any dashboard or automation references with the sensor holding the same value:

| Removed | Use instead |
|---|---|
| `sensor.*_wan_rx_bytes` | `sensor.*_total_rx` |
| `sensor.*_wan_tx_bytes` | `sensor.*_total_tx` |
