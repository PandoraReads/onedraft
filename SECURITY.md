# 安全与隐私说明

OneDraft 是**本地优先（Local-first）**的单机工作台，不搭建中心服务器，不上传你的视频素材或项目文件。

## API 密钥存储

- 大模型（DeepSeek / GLM / Kimi / Qwen 等）、配音平台（MiniMax / OpenAI 兼容 / Fish Audio / 火山引擎 / ElevenLabs）、Pexels / Pixabay、AI 封面生图、AI 视频生成（OpenAI 兼容 / 火山方舟 / MiniMax / 自定义接口）的 API Key 仅保存在你本机的用户配置目录：
  - 源码运行（macOS/Linux）：`~/.onedraft/ai_config.json`（大模型）、`~/.onedraft/media_config.json`（配音、素材站、生图、视频生成），权限 `0600`。
  - macOS 应用版：`~/Library/Application Support/OneDraft/`。
- 也可以通过环境变量传入（如 `DEEPSEEK_API_KEY`、`ZHIPU_API_KEY`）。
- 请勿将 `*.local.json`、`.env` 或包含真实 Key 的配置文件提交到 Git 仓库（仓库 `.gitignore` 已默认拦截）。

## 网络访问范围

只有在以下操作时才会发起外部请求：
1. 调用你自行配置的大模型 / 配音 / 素材站 / 生图 / 视频生成 API。AI 封面和 AI 视频按你所用平台的用量计费，只在你主动点「生成封面」「✦ 生成 AI 视频」（或外部 agent 调用对应 API）时发起。
2. 下载 B-roll 素材、封面或对标视频（按你的点击触发）。
3. 创作者账号监控（可选）：使用本机浏览器登录态读取你自己账号的后台数据，Cookie 仅保存在本机。

## 本地服务

工作台 HTTP 服务仅监听 `127.0.0.1`（回环地址），默认不对外网开放。请勿在未加鉴权反向代理的情况下将其暴露到公网。

## 报告安全问题

如果发现安全漏洞，**不要**在公开 Issue 里贴可利用的细节：优先用 GitHub 的私密漏洞报告（仓库 Security → Report a vulnerability），或者直接联系作者潘多拉（微信 `PandoraReads`，备注「OneDraft 安全问题」）。报告里请不要粘贴真实密钥。
