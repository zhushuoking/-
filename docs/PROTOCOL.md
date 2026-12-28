# Socket.IO 协议提案 v0.1

首版使用全量快照。标识符均为字符串，房号是保留前导零的六位数字字符串。时间为 Unix 毫秒。每条客户端消息含唯一 requestId，服务端以 Socket.IO ACK 返回成功或错误。除会话消息外，操作者始终来自已绑定连接。

| 客户端事件 | 额外字段 | 成功结果 |
| --- | --- | --- |
| session:guest | nickname | playerId、resumeToken |
| session:resume | resumeToken | 轮换令牌，重发所在房间及本人对局快照 |
| room:create | capacity，整数 2～5 | roomId，创建者成为房主 |
| room:join | roomId | 加入开放房间 |
| room:leave | 无 | 开局前离房，房主离开按入座顺序移交 |
| room:kick | targetId | 仅房主可在开局前移除其他成员 |
| room:ready | ready，布尔值 | 更新准备状态 |
| room:start | 无 | 仅房主，满员且全员准备才开局 |
| game:action | gameId、expectedVersion、windowId、action | 返回已提交版本 |
| game:sync | gameId | 重发本人快照 |
| room:rematch | 无 | 结算后房主重置为等待，清空准备状态 |

## 消息样例

事件 game:action。客户端只能提交意图，不能指定伤害或抽牌结果。

```json
{"requestId":"r17","gameId":"g1","expectedVersion":12,"windowId":"w8","action":{"type":"PLAY","cardIds":["c19"],"targetIds":["p2"]}}
```

成功 ACK 与失败 ACK 分别如下。

```json
{"ok":true,"requestId":"r17","version":13}
```

```json
{"ok":false,"requestId":"r18","code":"STALE_VERSION","version":13}
```

| GameAction.type | 参数 |
| --- | --- |
| PICK_HERO | heroId |
| ORDER | order 为 NORMAL、ASSAULT、GUARD 或 PLAN |
| PLAY、RESPOND | cardIds、targetIds，按选择顺序 |
| SKILL | skillId、cardIds、targetIds |
| CHOOSE | optionIds，仅选本窗口提供的选项 |
| DISCARD | cardIds |
| PASS、END_ACTION | 无 |

## 服务端推送

- room:state 包含 roomId、hostId、capacity、status、seats。座位含 playerId、nickname、ready、online、seatIndex。
- game:state 即 PlayerView，包含 gameId、version、round、phase、activeId、morale、deckCount、players、self、window、legalActions、publicLog。公开玩家字段为 playerId、heroId、hp、maxHp、armor、alive、handCount、equipment、order、公开身份或 null。self 包含本人的身份和手牌实例。选将前 heroId 可为空。
- window 包含 id、kind、actorId、deadlineAt。私有选项仅发给当前应答人。LegalAction 描述 type、可选牌和目标 ID、数量上下限与选项。组合合法性由服务器复验。
- game:over 包含 gameId、version、winner、reason、roles。最终快照也保存结果，重连不依赖一次性事件。

## 一致性

1. 先校验会话与房间，再按玩家、局号、requestId 去重。同内容重发返回缓存 ACK，同 ID 不同内容拒绝。禁止客户端提交 TIMEOUT。
2. 检查局号、版本、窗口和行动权，再校验牌归属、目标与费用。错误码包括 UNAUTHORIZED、ROOM_FULL、ROOM_NOT_FOUND、FORBIDDEN、NOT_READY、STALE_VERSION、WINDOW_CLOSED、NOT_YOUR_TURN、ILLEGAL_ACTION、REQUEST_CONFLICT。
3. 客户端忽略旧局或较低版本快照。版本落后时请求同步，不能自动重放出牌。重连令牌随机生成，仅经私有 ACK 传输，恢复后旧连接失效。禁止将令牌、私有种子、暗牌和未公开身份写入公共日志。
4. 联调样例。p1 在 v12 出斩击后进入 v13，p2 收到格挡窗口。重复 r17 仍返回 v13。p2 格挡后进入 v14，p2 生命不变。该例假定无额外技能与响应。
