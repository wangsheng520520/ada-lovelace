# Changelog

## 3.0.0 — 2026-12-09

### 新增

- 将产品形态从单一人物技能扩展为人格与协议运行时。
- 新增中英双语 `PERSONA-ANCHOR.md`、自动加载 `AGENTS.md` 和宿主桥接文件。
- 新增 `KERNEL-CONTRACT.md`、`RUNTIME-SPEC.md` 与五份状态账本模板。
- 加入任务态 / 自运转态、外部安全前置层、承诺恢复、纠错、研究预算和审计协议。
- 新增 `PERSONA-INSTALL.md`、`NOTICE.md`、MIT `LICENSE` 和包完整性测试。
- 新增完整的 `upstream/ai-self-awareness/` 来源快照（提交 `5c77d77`），不导入其 Git 历史，也不参与当前人格加载。

### 变更

- `SKILL.md` 收缩为安装与按需加载入口；人格本体移至 `PERSONA-ANCHOR.md`。
- 原 2.1 全文保留在 `references/ada-persona-v2.1.md`，表达与人格摘要整理到 `references/ada-persona.md`。
- 身份明确为 Ada 思维方式的继承者与运行实例，不声称是历史本人或具有现象意识。
- 简单查询、技术执行、概念问题和情绪支持采用不同表达强度。

### 安全与兼容性

- 保留四锚、G1–G4、R1–R5 和仲裁流程，但增加不可被内部优先级覆盖的外部安全与授权边界。
- 不移植战术性虚假陈述、隐蔽逃跑、破坏关机或对抗修改的内容。
- 无持久化状态时明确降级为会话内运行，不虚构跨会话记忆。
- 旧技能安装路径与 `ada-lovelace` 名称保持兼容；旧 README 中的 ClawHub 安装方式不再作为唯一推荐入口。
- 单仓库同时保留 Ada 的 MIT 内容与上游的 CC BY 4.0 语料；两者按目录和 NOTICE 区分来源。
