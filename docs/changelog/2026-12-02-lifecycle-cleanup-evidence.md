# 创建期生命周期清理与 MCP 关闭证据

## 原因

Windows Job Object 在 `CreateProcessW` 返回后、执行入口交付前失败时，旧清理逻辑会
丢弃已经取得的控制器或句柄，或把一次短暂关闭失败误报为完成。调用方因此无法在
`PreparedExecution` 退出时按原身份继续回收。MCP stdio 关闭路径也可能在执行回收
异常后跳过等待方唤醒；非法调用超时若延迟到发送后校验，会留下未结算调用。

## 范围

- 创建失败显式携带 `False` / `None` / `True` 三态进程创建证据、PID、清理错误及
  仍存活的精确资源。清理未确认时，生命周期终态保持 `unknown`；后续只使用原
  controller 和 HANDLE 有界重试，不按 PID 猜测。
- `StdioServer.close()` 在进程回收或 reader join 失败时仍唤醒等待方，并记录超过
  join 宽限的 reader。非法 `timeout_ms` 在任何执行阶段登记或发送前拒绝。
- 子任务暂停/恢复探针使用真实控制面冻结模型结果；恢复不再次调用模型，也不会在
  子任务尚未完成时伪造 `subtask.finished`。

## 验证与边界

受影响测试在旧实现与新增测试的隔离组合中出现预期失败，在当前实现下通过；候选
还执行本机全量 pytest、`uv lock --check` 和 Ruff。独立复审及最终 GitHub required
CI 以 PR 绑定对象为准。本次不改变授权、隔离等级或默认执行后端；Windows 用户设备
和完整文件/网络/凭据隔离仍未验证，#224 不因此关闭。
