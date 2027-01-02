# Codex instructions

Work only inside youtube-shorts-studio/. Read README.md first.

- Use official YouTube Data API v3 and YouTube Analytics API only.
- OAuth 2.0 scopes: youtube.upload for upload; yt-analytics.readonly for analytics. Request the minimum scopes and explain consent.
- Never commit client secrets, access/refresh tokens, account passwords, private videos or personal data. Use GitHub Actions Secrets or a secure secret manager; redact logs.
- Default mode is draft-only. Never publish until the owner deliberately enables it and confirms the channel, schedule, privacy defaults and content rights.
- Do not automate browser clicks, scrape YouTube, fake engagement, or use unlicensed music/video.
- Do not assume all AI generation is free. Implement mock providers and clearly label paid/limited providers.
- Build incrementally with tests and dry-run mode. CI runs tests only; no publishing or expensive media generation in CI.
- Use resumable uploads, retries with exponential backoff, idempotency tracking and clear upload status.
- Analytics compare videos at equal ages and use views, engaged views, watch time, average view duration, average view percentage, likes/comments/shares and audience-retention data where available. Do not optimize on raw views alone.
- Generate three draft candidates per day, not guaranteed three public uploads.
- Explain setup and errors in Chinese.
