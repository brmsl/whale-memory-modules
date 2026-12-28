# 金鱼记忆V2 模块仓库

这是「金鱼记忆V2融合版」主程序的模块仓库，供应用内「设置 → 模块 → 模块仓库」读取。

- 仓库地址：<https://github.com/brmsl/whale-memory-modules>
- 模块索引：<https://raw.githubusercontent.com/brmsl/whale-memory-modules/main/index.json>
- 模块目录：根目录下的 `*.whalemod`
- 模块配套安装包：Releases 里的 `a11y-v1`（`talkback.apk`）

## 当前模块

| 模块 ID | 名称 | 版本 | 文件 | 最低主程序 |
| --- | --- | --- | --- | --- |
| `wechat` | 微信读写 | 1.2.0 | `wechat.whalemod` | 2.1.8 |
| `modelapi` | 模型对接 API | 1.0.2 | `modelapi.whalemod` | 2.1.10 |

## 微信读写 1.2.0（通知触发 + 屏幕朗读依赖确认）

- 微信不在前台或停在别的聊天时，等待微信通知/弹窗：白名单私聊、白名单群聊命中 @我 / 关键词后，自动点通知跳进对应聊天，匹配通知里的新消息并回复，同时继续监听下一条通知。
- 实测确认：微信在系统「屏幕朗读 / TalkBack」关闭时不会向无障碍服务暴露聊天节点（返回 `com.tencent.mm/0/null` 空根节点），开启后立即恢复读取；原生鲸鲸同样依赖 TalkBack。模块页会检测屏幕朗读状态：未安装时按需提示安装并显示一次教程；已安装但未开启时提示「开启」并跳转无障碍设置；桥接状态显示“微信需要开启屏幕朗读（TalkBack）才能读取聊天”。
- 桥接读取宿主写入 `runtime.json` 的实例令牌，宿主重启桥接后旧实例自动退出，修复重复点击通知、重复回复的问题。
- 聊天列表页顶部搜索框不再被误判为聊天输入框，避免在会话列表页误建基线或误回消息。
- 需主程序 2.1.14+（实例令牌；2.1.15 优化屏幕朗读未开启提示）。

## 微信读写 1.1.x 配套屏幕朗读（TalkBack）

- 模块清单 `companions` 声明屏幕朗读 `TalkBack`（`com.google.android.marvin.talkback`）。
- 主程序安装/更新微信读写后检测设备是否已安装 TalkBack；没装会提示安装并显示一次开启教程，已安装则不显示。
- 配套安装包放在本仓库 Releases 的 `a11y-v1` 标签下，主程序按需下载并校验大小、SHA-256 后调系统安装界面。
- 卸载微信读写模块时，会一并卸载已安装的 TalkBack（系统卸载确认界面）。
- 教程状态记录在 `<数据目录>/wechat/a11y_tutorial.json`，每次重新安装微信读写会重置。
- 1.1.1 修复：桥接优先读取当前模块所在数据根目录的 `data/wechat/runtime.json`，避免旧目录残留的 `runtime.json` 把桥接状态写到错误目录，导致宿主显示“桥接没在运行 / 无障碍未开启”。

## 模型对接 API 1.0.1 修复

- 主程序 2.1.10 的 AndroidManifest 增加 `com.larus.nova`（豆包）、`com.tencent.mm`（微信）、`com.google.android.marvin.talkback`（屏幕朗读）的 `<queries>` 包可见性声明。
- 模型对接 API 1.0.1 的 `available()` 在 `app.getAppName` 受 Android 11+ 包可见性限制返回空时，改用 `context.getPackageManager().getPackageInfo("com.larus.nova", 0)` 复核，避免把已安装的豆包误判为未安装，导致模块一直显示“未就绪”。
- 该版本要求主程序 2.1.10 及以上（旧主程序缺少 queries 时仍可能无法就绪）。

## 模型对接 API 1.0.2（悬浮窗滑动修复）

- 华为平板豆包悬浮小窗会把窗口缩小渲染，但无障碍节点仍是未缩放的窗口内部逻辑坐标（例如窗口逻辑 1024×1477，屏幕上只显示约 600×847）。旧版按整屏/根节点坐标做 `swipe/click`，会滑到或点到背后的微信上。
- 1.0.2 在悬浮窗内不再使用屏幕坐标：滚动改为先点豆包自己的「回到底部」按钮，其次对 `message_list` 执行无障碍 `ACTION_SCROLL_FORWARD`；对话列表、抽屉开关、切换对话等改用无障碍 `ACTION_CLICK`/`ACTION_SCROLL_FORWARD`，只有豆包全屏前台时才允许坐标兜底。
- 需配合主程序 2.1.10+ 使用。

## 安装方式

1. 安装 2.1.8 及以上版本的主程序 APK（只含主程序，不含模块）。
2. 打开「设置 → 模块」，在模块仓库中安装需要的模块，或下载 `.whalemod` 后用「安装模块包」从本地安装。
3. 模块可单独停用、启用、卸载；卸载不会删除主程序的记忆数据。

模块包是 zip 结构的 `.whalemod` 文件，必须包含 `module.json`。