# Codex 与 DeepSeek 协作规范

本文件适用于整个仓库。两端通过 Git 分支、提交和 PR 交接。以仓库实际提交为准，无需共享账号、密钥或聊天记录。

## 开工顺序

1. 阅读 [项目首页](README.md)、[规则](docs/GAME_RULES.md)、[架构](docs/ARCHITECTURE.md)、[协议](docs/PROTOCOL.md) 和 [任务表](docs/TASKS.md)。发现冲突先写出具体输入、预期结果及影响范围。
2. 从最新 main 建立独立分支，例如 codex/S01-contracts 或 deepseek/E01-turns。用 Issue 或 PR 标明任务编号、负责人和预计改动路径。先查已有认领，避免重复实现。
3. Codex 维护 client、server（bots 除外）、shared、构建配置和集成测试。DeepSeek 维护 engine、server/src/bots 和 tests/engine。双方互审，项目负责人裁定玩法分歧。
4. 跨模块变更先提交类型、协议样例和兼容性说明，由另一方审阅。共享接口合并后双方同步 main。禁止各自复制一份类型或直接修改对方模块来消除编译错误。
5. 只提交本任务文件，不覆盖他人未提交改动，不强推 main。不要提交令牌、.env、私有日志、构建产物、依赖目录及来源不明素材。

## 开发约定

- TypeScript strict，文件和文档使用 UTF-8。规则运算放在引擎，网络、计时和会话归服务端。客户端不推断隐藏信息。
- 每个规则改动附正常、非法、边界测试。联网改动增加双客户端测试，检查重复请求、掉线和视图隔离。
- S01 初始化后从仓库根目录运行 npm ci、npm run typecheck、npm test、npm run build。当前文档阶段尚无这些脚本。未执行的检查如实写明。
- 提交示例为 feat(engine): E01 implement turn order。PR 写明测试结果、已知限制及需要对方联调的部分。规则和协议改动同步更新对应文档及变更记录。

## 交接模板

```text
任务编号 / 分支 / 提交：
改动路径：
实现内容和未完成项：
接口变动及输入输出样例：
测试命令、实际结果及复现步骤：
需要对方处理的事项：
```

## DeepSeek 首次接手

先做 E01 的确定性测试设计。覆盖 2 人轮换、5 人分配、空牌堆、死亡跳座、非法动作不改状态。S01 合并后实现引擎导出接口，提交最小可复现动作序列供 Codex 接入。请勿在引擎里创建 Socket 服务或 UI。
