# 2026-11-23 Apple Silicon 本地预览包预验

当时以 `4f6556b1b0dd90856305beacedae997d66149ba3` 构建 `0.1.1` 的
`macos-arm64` App。预验原件由旧文档提交 `be75c7c4a87fbc2988289f8cbce074df4055efa3`
恢复，收据、日志和校验清单均保留原字节。见[原始证据索引](../evidence/preview-preflight-2026-11-23/README.md)。

## 当时完成的检查

- Tauri release App 构建、ad-hoc 资源封套、原生 `codesign --verify --deep --strict`、
  归档往返、checksum 与资源清单校验均通过。
- 解包后的 `tianshu-desktop --verify-bundle` 退出码为 0，只覆盖资源校验。
- 随包 Python 和模块以生成的假值验证了启动环境取值、缺变量时提前返回认证错误、
  明文脱敏、只读凭据和退役 Keychain 的拒绝行为。探针未调用模型服务。
- 收据记录归档 SHA256 为 `bb7a77394e81320c63aec191b98cff7283fff936a051cb94f70d911fa2de2fdf`。
  归档原先保存在旧工作树的 Git 忽略目录。回填时旧路径已不存在，未找到可重新校验的归档。

## 与主干及最终验收的关系

Worker 启动恢复与心跳收尾已随 [#243](https://github.com/lorek666/tianshu-agent/pull/243)
（`0713e16d`）合入。环境变量凭据契约和迁移实现分别由
[#248](https://github.com/lorek666/tianshu-agent/pull/248)（`c149dcd3`）和
[#251](https://github.com/lorek666/tianshu-agent/pull/251)（`1ba2621a`）合入。
旧源码候选 `4f6556b` 未进入主干祖先链，没有该 SHA 的 required CI 或 main push CI。
预验包与 `e87a38c` 生成的同版本预览草稿分别对应各自的源码和证据。见[发行状态对账](2026-11-24-release-status-reconciliation.md)。

当时 `--data-root` 无法隔离账户级维护锁和恢复注册表，因此没有运行安装脚本或启动
原版 GUI、Host 和 Daemon。首次安装、`runtime_smoke`、核心任务、取消与重启、零孤儿、
进程崩溃恢复、升级回退、卸载保留数据、备份恢复及候选 SLO 均留待最终候选验收。
最终归档和实机证据须绑定当时的受保护 `main` 提交和未占用版本。见[发布门禁](../../CONTRIBUTING.md#8-发布)。
