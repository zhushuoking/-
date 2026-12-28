# 技术架构

采用 TypeScript 严格模式与 npm workspaces。以下均为计划目录，初始化任务负责创建代码。浏览器通过 Socket.IO 向服务器提交意图，服务器调用独立规则引擎，按接收人生成视图。SQLite 用于战绩，首版活跃对局留在单进程内存，进程重启后无法恢复。

| 目录 | 职责 | 依赖 |
| --- | --- | --- |
| client | Vue 3、Vite、Pinia、CSS、GSAP。views 放大厅、房间、牌桌和结算，components 放手牌、角色和技能，network 收发快照 | shared |
| server | Node.js、Fastify、Socket.IO。rooms 管座位和准备，sessions 管恢复，network 校验输入，database 记结果 | shared、engine |
| engine | Game、TurnManager、DeckManager、DamageSystem、EffectStack、SkillSystem、VictorySystem 以及 cards、heroes、rules | shared |
| shared | types、protocol、constants、data。对外类型、运行时校验、公开卡牌与武将定义 | 无业务依赖 |
| tests | Vitest 单元、集成、双客户端测试 | 按测试对象导入 |

## 引擎边界

以下 TypeScript 签名为 S01 的目标。公共类型放 shared，内部 GameState、GameConfig、Transition 归 engine。GameConfig 包含有序座位、局号和规则版本。Transition 是成功时的新状态与内部事件，或失败时的错误码。

```ts
createGame(config: GameConfig, seed: string): GameState
getLegalActions(state: GameState, playerId: string): LegalAction[]
applyAction(state: GameState, playerId: string, action: GameAction): Transition
projectView(state: GameState, playerId: string): PlayerView
```

- 引擎不读网络、数据库和系统时钟。洗牌和随机抽取由服务器提供的私有种子驱动，随机进度随状态保存。同种子及动作序列应生成相同结果。
- 服务器按房间串行处理。成功后原子替换状态、递增版本、为每人分别投影。失败保留原状态。超时由服务器提交内部动作，绑定局号与窗口 ID，过期回调失效。
- 响应栈保存来源、目标队列、当前应答者、待执行效果和返回阶段。引擎运行至下一个选择点或结束，服务器管理截止时间。
- 客户端只渲染最新视图。动画可跳过，重连清空旧动画。机器人将来使用玩家视图和合法操作，不读取完整状态。
- 生产部署规划为 Docker 单实例、Nginx 反向代理和 HTTPS。多人联机前检查 WebSocket 转发、来源限制和日志脱敏。
