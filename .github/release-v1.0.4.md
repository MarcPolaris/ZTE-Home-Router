### ✨ Features

- **设备跟踪实体显示名改用路由器备注名**：优先级调整为 路由器备注名（DevName）> App 别名（AliasName）> 设备自报主机名（HostName）。离线设备同样显示备注名，不再被自报主机名覆盖
- **跟踪实体仅由主路由创建**：Mesh 组网时只有主路由（controller）创建跟踪实体，从属路由（agent）不再重复创建，避免同一设备的实体被从属路由抢注后名字退化。主路由通过 topology 接口自动识别，识别不到时按单路由器处理，不影响独立路由使用
- **跟踪实体默认启用**：HA 2026.12 框架默认禁用跟踪实体，本集成恢复默认开启，新设备接入即可见
- **显示名防降级缓存**：接口偶发未返回名称时沿用最近一次有效名称，避免显示名被 unknown 覆盖；改名与清空备注仍即时生效

### 🐛 Bug Fixes

- 修复多台 ZTE Mesh 路由器接入同一 HA 时，因 HA 2026.12 将跟踪实体 `unique_id` 强制为 MAC 地址，导致跨路由 unique_id 冲突（日志刷 `does not generate unique IDs` 报错）
- 修复重载配置后设备显示名在"备注名"与"自报主机名"之间随机跳变（实体所有权被从属路由抢走）

### 📝 Notes

- 从属路由接入的设备可在主路由"接入设备"组下查看，备注名数据仅主路由持有
- README 文档调整为中文优先排版

---

### ✨ Features

- **Device trackers now display the user-set device names**: priority changed to router alias (DevName) > app alias (AliasName) > self-reported hostname (HostName). Offline devices keep their aliases instead of falling back to raw hostnames
- **Trackers are now created only by the master router**: in a mesh, only the master (controller) creates tracker entities; slave routers (agent) no longer duplicate them, preventing entity ownership from being stolen by slaves. The master is auto-detected via the topology endpoint; when topology is unavailable the entry behaves as a standalone router
- **Trackers are enabled by default**: HA 2026.12 disables scanner entities by default; this integration re-enables them so newly connected devices are visible right away
- **Display name anti-downgrade cache**: when a poll hiccup returns no name, the last meaningful name is kept instead of degrading to unknown; renames and cleared aliases still apply immediately

### 🐛 Bug Fixes

- Fix cross-router `unique_id` collisions when multiple ZTE mesh routers are connected to the same HA instance (HA 2026.12 forces tracker `unique_id` to the MAC address, flooding the log with `does not generate unique IDs`)
- Fix device names randomly flipping between alias and raw hostname after config reloads (entity ownership stolen by slave routers)

### 📝 Notes

- Devices connected to slave routers are listed under the master router's device group; alias data exists only on the master
- README documentation reordered with Simplified Chinese first
