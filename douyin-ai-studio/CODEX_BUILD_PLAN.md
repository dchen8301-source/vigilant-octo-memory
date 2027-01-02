# Codex build plan

## Goal
Build a cloud-first Douyin AI original short-video studio for three daily draft candidates, with automated editing, authorized publishing and data-driven iteration.

## Phase 1 — executable foundation
- Python 3.11+ package, CLI, typed config and mock adapters.
- doctor command checks FFmpeg availability, config and directories.
- plan --count 3 creates three distinct draft briefs in JSON/Markdown.
- Unit tests run without network credentials.

## Phase 2 — video production
- Script generation adapter with mock fallback.
- Visual asset provider interface; accept user-owned/licensed assets.
- TTS provider interface with mock fallback.
- FFmpeg renderer for 1080x1920 MP4, captions and cover.
- Quality report and provenance manifest per output.
- Do not claim AI video generation is free; provider costs and limits must be explicit.

## Phase 3 — Douyin integration
- Implement OAuth and upload/publish only against current official API docs.
- Verify app review, scopes, account authorization, upload protocol and moderation status.
- Require a visible confirmation step for each publish action.
- Store tokens only in a secure secret store; redact all logs.

## Phase 4 — analytics and optimization
- Fetch metrics only for authorized account and permitted items.
- Save timestamped snapshots.
- Compare posts at equivalent ages; use rates and retention where available, not raw views alone.
- Recommend one or two next experiments; don't automatically change unrelated settings.

## Phase 5 — cloud orchestration
- CI: tests/lint only.
- Scheduled workflow: create draft plans and sync authorized metrics.
- Rendering should run only when explicitly triggered or on a suitable compute provider; avoid exhausting GitHub Actions minutes.
- Publishing remains approval-gated.

## Acceptance criteria
- doctor works in mock mode.
- Three unique daily draft plans are generated.
- A sample video can be rendered from owned sample assets when FFmpeg is available.
- Tests pass without any API key.
- Publishing is impossible when DOUYIN_PUBLISH_ENABLED=false or scopes are missing.
- Metrics reports clearly distinguish unavailable metrics from zero values.
