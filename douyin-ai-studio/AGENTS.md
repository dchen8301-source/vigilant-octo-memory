# Instructions for Codex

Build this project in small, testable increments. Read this file and README.md first.

## Hard constraints

- Use official Douyin Open Platform APIs only for account authorization, publishing and metrics.
- Publishing is OFF by default. Do not implement hidden/unattended posting or bypass any user-visible confirmation required by Douyin's policies. The account owner must clearly see and authorize each publishing action.
- Never ask the user to paste credentials into chat or commit credentials. Use environment variables / GitHub Actions Secrets. Redact tokens from logs.
- Do not scrape Douyin, automate UI clicks, fake views/likes/comments, or reuse third-party copyrighted videos without documented rights.
- Keep generated assets traceable to their prompt/provider/source and license.
- Treat API permissions, review, quotas and rate limits as external dependencies. Never claim an endpoint is available until verified against current official docs and granted scopes.
- No paid API is assumed. Add provider interfaces and a mock mode so tests run without keys. Clearly label features that require paid providers.
- Do not run expensive generation or publish jobs automatically in CI. CI should run lint/tests only.
- Preserve existing files in the parent repository; work only under douyin-ai-studio/.

## Implementation milestones

1. Python package and tests; config validation; mock provider.
2. Content planner: three original draft briefs per day, with diversity and no duplicate scripts.
3. Media pipeline: original/licensed assets, optional TTS adapter, FFmpeg vertical 1080x1920 render, subtitles, cover, metadata and quality checks.
4. Douyin OAuth adapter using official docs; token refresh and secure storage; no secrets in repo.
5. Publishing draft queue with explicit confirmation UI/action and idempotency; publishing disabled until credentials and required scopes exist.
6. Authorized metrics adapter; daily snapshots; metrics include views, likes, comments, shares and completion/retention where available.
7. Analytics that compare videos by cohort and age; propose controlled experiments; avoid optimizing solely for views.
8. Scheduler for draft generation and metrics sync. Publish requires visible owner approval; don't auto-enable posting.

## Quality

- Add unit tests for each module.
- Provide dry-run and mock mode.
- Use structured logs with secret redaction.
- Validate aspect ratio, codec, duration, file size and audio.
- Explain all setup steps in Chinese.
