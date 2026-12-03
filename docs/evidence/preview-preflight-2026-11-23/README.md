# Apple Silicon 本地 App 预验

执行日期：2026-11-23。源码提交：
`4f6556b1b0dd90856305beacedae997d66149ba3`，源码 tree：
`7ebb1eb9070e3aad54a8948536c5f541f45475bc`。
环境为 macOS 26.6.2（25G83）/ arm64 / Apple M4；
完整环境和源码子树见 [candidate-environment.json](candidate-environment.json)。

本目录记录本地预验，**不构成最终发行验收，发布仍被阻断**。依维护者要求，本轮没有推送、
创建或合并 PR、触发发行工作流或修改 Release。最终结果及未执行项逐项记录在
[acceptance-status.json](acceptance-status.json)。

## 已取得的证据

- `build-bundle.receipt.json`：`uv run --frozen python scripts/build_release.py` 成功，
  绑定上述已提交源码、`0.1.1`、`macos-arm64` 和仓库锁定的 Python runtime。
- `package-app.receipt.json`：真实 Tauri release 构建及归档成功。原始输出记录封装后 App、
  归档前 App 和受限往返提取后的 App 均通过
  `codesign --verify --deep --strict --verbose=4`。免费 ad-hoc 封套不表示具备发布者签名或公证。
- [verify-static.report.json](verify-static.report.json)：归档、资源清单、发行身份、
  文件集合和 checksum 校验通过。调用显式指定 `run_smoke=False`，
  原始报告保留 `runtime_smoke.status=not_run_by_caller`。
- `extract-verified-archive.receipt.json`、`native-codesign-extracted.receipt.json` 和
  `native-resource-verifier.receipt.json`：再次解包已核验归档，原生验签通过；
  解包后真实 `tianshu-desktop --verify-bundle` 退出码为 0。
  该命令只校验资源，不启动 GUI、Host 或 Daemon，不能记作原生界面启动通过。
- [缺变量报告](bundled-credentials-missing.report.json)与
  [有变量报告](bundled-credentials-present.report.json)：以归档内原版 Python 和模块，
  在两个独立子进程中验证 OpenAI Chat、Responses、Anthropic 的环境变量取值、
  状态不回显明文、Secret 表示及脱敏、只读拒写和退役 Keychain selector 拒绝。
  缺变量时通过真实模型路由得到非重试 `auth` 错误，网络审计事件为空。
  有变量时仅注入当次生成的惰性假值，不读取真实 key，不调用模型服务。
  无配置数据根，仅验证配置的内存 JSON 往返；不算磁盘持久化、UI 或核心任务验收。

归档为 `Tianshu-Agent-0.1.1-macos-arm64.app.tar.gz`，大小 `39624008` 字节，
SHA256：

```text
bb7a77394e81320c63aec191b98cff7283fff936a051cb94f70d911fa2de2fdf
```

原归档、checksum 和 manifest 已逐字节复制到本地 ignored 目录保留，位置、大小和摘要见
[artifact-retention.json](artifact-retention.json)。二进制不提交至源码仓库，也未上传。
先前只读核查已发现 `0.1.1` 同名草稿，因此该预验包不能覆盖旧草稿；
最终候选须选择当时未占用版本，并重新绑定最终 main、构建和验收证据。

## 原版运行验收的隔离阻断

`--data-root` 只隔离业务数据。生产维护锁根由 OS UID 固定，
恢复注册表 Home 由 OS 账户接口取得；普通持久 EventLog 准入会观察该注册表并取得 restore gate。
`release_smoke` 虽创建临时数据根，仍会启动这条原版准入路径；安装脚本在正式换装前也会调用它。
逐文件摘要、调用点和原始源码摘录见
[isolation-source-evidence.json](isolation-source-evidence.json)。

本轮没有访问真实恢复注册表、取得用户全局维护锁、启动 Host/Daemon 或运行安装脚本。
没有改 HOME、增加测试启动钩子、替换产品模块或修改成品来制造通过结果。
凭据组件探针只加了拒绝网络的审计观察器；未改产品实现，也不被记为原版 App 运行验收。

按 [CONTRIBUTING §8](../../../CONTRIBUTING.md#8-发布) 和
[PRD §11.1](../../PRD-v1.md#111-工程评审后的交付顺序与发布门禁2026-11-11)，
不强制新建 OS 测试账户，但不能安全隔离的原生项目须保留为未验证。
因此本轮没有完成首次安装、GUI 启动、runtime smoke、核心任务、取消/重启/重连、
零孤儿、崩溃恢复、升级回退、卸载保留数据或备份恢复。

候选 SLO 和空闲/执行资源趋势也未执行。现有 `measure_slo.py` 默认指向源码目录，
不能直接把其结果当作本归档的最终验收；阈值文件摘要已记录在状态文件中，没有降低阈值、
减少正式样本或用 smoke 替代正式测量。长时稳定性仍未验证，首发限定预览不要求付费签名、
公证、自动更新或强制 soak。

## 远端依赖与复核方式

本地候选尚未进入 main，没有属于本候选的 required CI 或同 SHA main push CI。
这组证据必须经后续推送、受保护 PR 和 CI 才能取得；维持暂停推送时无法补齐。
最终 main 和版本确定后，发行归档及原版实机验收须重新绑定，不能将本目录直接标为最终通过。

各 `*.receipt.json` 保存实际命令、起止时间、退出码及原始输出摘要。
`*.txt.gz` 为对应原始输出的无损压缩，包括资源校验器成功时的空输出；
解压后的 SHA256 应与收据一致。`*.py.txt` 是封存时的本地运行器和探针；
公共运行器在构建后增加了向凭据探针传入独立环境的可选参数，构建实际命令以收据为准。
`SHA256SUMS` 覆盖本目录除自身外的材料。

本次只回填证据与文档，不改产品代码、测试、契约、安装脚本或阈值。静态门禁、
代码子树与原始证据一致性检查见 `final-gates.json`。不重跑相同代码树的完整测试，
也不把此前源码测试或独立代码复审扩大成产品包验收。
