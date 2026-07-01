# 登录系统（Login System）需求与软件设计说明

版本：1.0

作者：软件测试作业团队

目的：本文档用于评审登录系统的功能需求、非功能需求与软件设计，供 LLM 与人工评审使用。设计包含若干复杂且看似合理的架构和边界情形，以便发现模糊处与潜在缺陷。

----

## 一、背景与目标

目标是设计并实现一个可扩展、可审计并具备高级安全防护能力的用户认证与会话管理子系统（Login System），作为更大平台的认证层。主要能力包括：注册、登录、会话管理、令牌管理（短期访问令牌与长期刷新令牌）、多因素认证（可选）、设备管理、审计日志与风控（防暴力、速率限制、异常登录检测）。

受众：测试工程师、架构评审者、安全评审者、后端实现者。

约束与假设：
- 假设系统部署在云环境（Kubernetes），可使用外部 Redis、Postgres、对象存储。 
- 假设上层应用通过 REST/HTTP 或 gRPC 调用认证 API。 
- 要求文档独立于已有代码实现。

----

## 二、范围（Scope）

包含：
- 用户注册（本地密码、邮箱/手机验证流）
- 用户登录（密码、TOTP）
- 会话与令牌管理（JWT 访问令牌、旋转刷新令牌）
- 设备绑定、会话列表、强制登出
- 密码重置流程（含一次性短码/链接）
- 审计与风控（登录失败阈值、IP/设备异常检测、速率限制）

不包含（由其他系统负责）：
- 用户资料编辑（口令之外的 profile 字段由用户服务负责）
- 第三方 SSO（OAuth/OIDC）初版中仅提供扩展点，不实现第三方登录适配。

----

## 三、主要角色与用例

角色：匿名用户、注册用户、管理员、风控服务。

高优先级用例：
1. 注册账户：用户提交邮箱/手机 + 密码，需进行验证码验证。
2. 登录：用户提交凭据获得短期访问令牌和刷新令牌。支持可选 TOTP 二次验证。
3. 刷新访问令牌：使用刷新令牌旋转机制获取新访问令牌，并替换刷新令牌。
4. 登出：用户使当前会话失效。
5. 列出会话/设备：用户查询并可终止历史会话。
6. 密码重置：触发一次性短码或加密链接；完成后撤销旧令牌。

低优先级用例（评审关注点）：
- 设备黑名单、单设备登录白名单策略（可配置）
- 多设备并发登录限制

----

## 四、功能需求（详细）

FR-1 注册
- 输入：邮箱/手机、密码、可选 invite-code
- 验证：发送验证码（邮箱/短信），验证码有效期 10 分钟；同一 IP 注册频率受限。
- 密码策略：最小 12 字符，包含大小写、数字和特殊字符，禁止常见弱口令列表。

FR-2 登录
- 支持：邮箱/手机 + 密码；可选 TOTP 二次验证。
- 成功：返回短期访问令牌（JWT）与刷新令牌（opaque token）。

FR-3 刷新与旋转
- 刷新令牌为长寿命 opaque 值，服务器以“一次性使用”方式存储并在刷新时替换（rotation），以防止令牌被窃取后重放。
- 同时保存刷新令牌的设备/指纹/绑定信息；发现异常（旧刷新令牌被重放）需触发风控流程并撤销相关会话。

FR-4 会话管理
- 每次登录创建会话记录（user_id, device_id, issued_at, last_used、ip、user_agent、revoked_flag）。支持按用户列出并终止会话。

FR-5 密码重置
- 发送带一次性短码或签名链接；短码 10 分钟有效，签名链接 1 小时有效；重置完成后使该用户所有刷新令牌失效。

FR-6 审计与风控
- 记录所有认证相关事件（登录成功/失败、刷新、登出、密码修改、重置请求），保留至少 90 天。
- 支持基于阈值的自动封禁：如 5 次失败 within 10 分钟 -> 临时封禁 15 分钟。
- 异常检测示例：同一账号在短时间内从多个相距较远的地理位置登录 -> 标记并要求额外验证。

FR-7 管理接口
- 管理员可以按用户强制登出、列审计日志、调整速率限制阈值。

----

## 五、非功能需求（NFR）

- 可用性：99.95%（认证接口应使用多可用区部署）
- 吞吐：单实例峰值认证请求 500 rps，系统能水平扩展到 2000 rps
- 延迟：常规登录（密码验证）p95 < 200ms（不含外部邮件/短信发送）
- 安全性：密码使用 Argon2id（适当参数）；访问令牌使用短 生命周期（如 15 分钟）；刷新令牌存储可撤销，支持 token rotation 与绑定设备。
- 隐私/合规：按需支持删除/匿名化审计数据；设计兼容 GDPR 要求（数据可导出、删除请求处理流程）。
- 可观测性：每个 API 路径暴露 Prometheus 指标；关键操作产生结构化日志、可追踪的分布式追踪（OpenTelemetry）。

----

## 六、架构设计（高层）

整体分层：API 层（HTTP/gRPC） -> 业务服务层（Auth Service） -> 支持服务（User Store、Session Store、Token Store、Cache、Message Queue）

主要组件：
- Auth API：暴露 REST/gRPC，做请求校验、速率限制、IP 黑白名单检查。
- Auth Service：负责注册/登录/刷新/登出/密码重置逻辑，包含安全策略实现。
- User Store（主数据存储）：关系型 DB（Postgres），存储用户基本信息（id、email、password_hash、salt、status、mfa_secret、created_at）。
- Session/Token Store：刷新令牌和会话记录存于 Postgres；为提高性能，活跃会话、短期元数据缓存到 Redis，刷新令牌也可存 Redis+持久化策略。
- Cache（Redis）：用于速率限制、短期 session 缓存、device 指纹缓存。
- Message Queue（可选 Kafka/RabbitMQ）：用于异步发送邮件/短信、审计事件入库与风控告警。
- Audit / SIEM：审计流入日志系统（ELK/Opensearch），并输出到 SIEM。

数据流（登录）简述：
1. 客户端 -> Auth API：POST /auth/login
2. API 校验并限流 -> 转发到 Auth Service
3. Auth Service 验证凭据（查 User Store）、检查风控规则
4. 成功：生成访问 JWT（短期）与 opaque 刷新令牌，写入 Token Store 并将会话写入 Session Store；审计事件入队。

扩展点：支持用 HSM 签发 JWT（RSA），并提供密钥轮换策略（小窗口的并行验证）。

----

## 七、数据模型（示例）

User
- id: UUID
- email: varchar (unique)
- phone: varchar (nullable)
- password_hash: varchar
- password_salt: varchar
- mfa_enabled: boolean
- mfa_type: enum [TOTP, SMS]
- mfa_secret: encrypted
- created_at, updated_at

Session
- id: UUID
- user_id: UUID
- device_id: varchar
- ip: inet
- user_agent: text
- issued_at, last_used, expires_at
- revoked: boolean

RefreshToken (opaque stored server-side)
- token_id: UUID
- user_id: UUID
- session_id: UUID
- issued_at, expires_at
- previous_token_id (用于检测重放)
- revoked: boolean

AuditEvent
- id, user_id?, event_type, metadata(jsonb), timestamp

----

## 八、安全设计要点与边界情形（供评审重点关注）

1) 密码存储：使用 Argon2id，参数需随时间调整；禁止把散列参数硬编码到代码中。

2) 访问令牌与刷新令牌的权衡：访问令牌采用 JWT（利于无状态授权），但出于可撤销性考虑需短生命周期并结合黑名单/缓存；刷新令牌为 server-side 存储的 opaque 值并使用 rotation。请评审：如何在多副本环境确保刷新令牌的原子替换（建议使用数据库事务或 Redis 的 Lua 脚本）。

3) Token 重放检测：保存 refresh token 的 previous_token_id 链，若检测到旧 token 使用则视为被盗并撤销相关会话链。

4) 并发注册/重复注册竞态：同一邮箱并发注册可能触发唯一索引冲突；需在 DB 层捕获并返回幂等提示，同时记录审计事件。

5) 登录异常与速率限制：速率限制需按 API Key / IP / 账号三维组合应用，避免合法用户被误伤；评审思考阈值与误杀补救。

6) 可配置的会话并发策略：评审是否允许“单会话模式”（新登录自动使旧会话失效）与“多会话模式”。

7) 密钥管理与轮换：JWT 签名密钥采用非对称 RSA（或 ECDSA），并配合 KMS/HSM 管理；密钥轮换需支持短期并行验证。

8) 隐私/审计：审计日志需脱敏策略；某些审计事件可能包含 PII（如 IP、user agent），需要加密或访问控制。

----

## 九、错误处理与一致性模型

- 在刷新令牌旋转时，为避免并发导致的 race condition，建议在 DB 中对 refresh token 的替换使用乐观锁（version）或事务锁（select ... for update）；若使用 Redis，使用 Lua 脚本实现原子替换并返回操作结果。
- 对于会话列表和强制登出：强制登出需同时撤销 DB 中的刷新令牌并将访问令牌加入短期黑名单（缓存），保证在边界短时间内不会再使用旧访问令牌。

一致性权衡：为性能可采用缓存+DB 双写读优先（Read-Through）策略，但在安全性关键操作（如刷新/撤销）应以 DB 强一致性为准。

----

## 十、部署、扩展与运维建议

- 部署：容器化（Docker），Kubernetes 多副本部署，使用 Horizontal Pod Autoscaler。数据库使用主从与读写分离，重要写操作走主库。
- 缓存层：Redis 集群用于速率限制、临时 session 缓存与黑名单；注意 Redis 持久化策略以避免重启丢失关键刷新令牌（建议刷新令牌主存放在关系型 DB，Redis 作加速层）。
- 背压与削峰：对外发邮件/短信使用异步队列；对外部依赖添加重试与熔断。
- 灾备：关键数据（用户、session、audit）定期备份与跨可用区复制。

----

## 十一、测试策略（供评审与测试用例生成）

测试种类：单元测试、集成测试、端到端测试、安全测试、模糊测试（fuzzing）、负载测试、故障注入测试。

推荐测试用例（示例）：
- 注册流程正常与异常路径（验证码失效、重复邮箱、弱密码）。
- 并发刷新令牌：模拟并发两个客户端用同一刷新令牌并验证其中一个应被拒绝并触发安全告警。
- 重放攻击场景：旧刷新令牌重放后的系统响应与会话撤销。
- 密钥轮换兼容性：旧签名令牌在轮换窗口内仍被接受一次。
- 速率限制误杀用例：在 NAT 场景下大量同 IP 合法用户请求是否被误封。
- 恶意登录模式：模拟分布式暴力破解、异常地理位置登录、token 劫持后的访问。

测试数据与环境：
- 使用隔离的测试 DB 与 Redis；对集成测试使用可回放的邮件/短信伪适配器。

----

## 十二、评审关注点（列出若干有争议或需决策的设计点）

1. 刷新令牌存储：是否仅存 DB（强一致、可撤销）还是 DB+Redis（性能与复杂性权衡）？
2. 访问令牌采用 JWT 的收益是否大于撤销复杂性的成本？是否改用短期 opaque token？
3. 刷新令牌 rotation 的实现细节：如何保证跨多个后端副本的原子性？（事务 vs 分布式锁）
4. 风控策略阈值设置与误杀补救流程如何定义？是否需要“可疑但不阻断”的分级处理？
5. 审计日志的保留期限与脱敏策略（合规需求）。

----

## 十三、交付物（评审后交付清单）

- 完整的 API 规范（OpenAPI / gRPC proto）
- 数据库 schema 与迁移脚本
- 安全测评报告与渗透测试记录
- 自动化测试（单元 + 集成 + e2e）与负载测试脚本
- 部署与运行手册（Kubernetes manifests、配置说明）

----

## 十四、附录：示例 API 概览（简要）

POST /auth/register  -- 注册
POST /auth/login     -- 登录（返回 access_token, refresh_token）
POST /auth/refresh   -- 刷新（接受 refresh_token）
POST /auth/logout    -- 登出（使当前会话失效）
GET  /auth/sessions  -- 列出会话
POST /auth/password-reset/request -- 请求重置
POST /auth/password-reset/confirm -- 确认重置

每个接口均应返回统一错误码结构，并在响应头携带请求 trace-id 以便追踪。

----

结束语：本文档提供了一个较为完备但可讨论的认证系统需求与设计草案。请评审者着重检查“刷新令牌的一致性模型”“密钥轮换与撤销策略”“风控阈值与误杀补救”，并给出对性能/复杂性权衡的建议。
