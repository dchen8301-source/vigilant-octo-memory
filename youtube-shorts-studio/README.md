# YouTube Shorts AI Studio

Cloud-first project for creating original YouTube Shorts, rendering vertical videos, preparing uploads through the official YouTube Data API, and analyzing channel performance.

## Target

- 3 original Shorts draft candidates per day.
- Vertical 9:16 output (1080x1920 target), captions, voiceover, title, description and tags.
- FFmpeg rendering from original or properly licensed assets.
- Official YouTube upload using OAuth 2.0 and resumable uploads.
- Authorized YouTube Analytics reports and experiment recommendations.
- Windows 7 PC is only a browser/control terminal; heavy jobs run on supported cloud runners or compute.

## Important launch limitations

The draft production workflow is operational; live publishing and analytics remain unconfigured. You must create a Google Cloud project, enable YouTube Data API v3 and YouTube Analytics API, configure OAuth consent and a Desktop/Web OAuth client, and authorize your own channel. Never commit OAuth secrets or tokens. Use GitHub Actions Secrets or a secure runtime secret store.

YouTube API uploads can be subject to project verification/audit requirements and quota policy. The project starts in draft-only mode. Public publishing should only be enabled after the owner configures OAuth, reviews the generated video/metadata and deliberately enables the publishing workflow. A scheduled workflow must not publish automatically until the channel owner has explicitly enabled that behavior and all applicable YouTube requirements are met.

## Official API

- Upload: https://developers.google.com/youtube/v3/docs/videos/insert
- Upload guide: https://developers.google.com/youtube/v3/guides/uploading_a_video
- Analytics: https://developers.google.com/youtube/analytics
- Audience retention: https://developers.google.com/youtube/analytics/channel_reports

The YouTube Data API supports video uploads through videos.insert and OAuth scope youtube.upload. YouTube Analytics API requires channel-owner authorization and supports viewing and engagement reports. Shorts classification depends on YouTube's current format rules; rendering vertical alone does not guarantee distribution.

## Cost-conscious architecture

- GitHub Actions: tests, planning, scheduled video draft rendering; free quota/availability is limited. Metrics sync is not yet scheduled.
- FFmpeg: free open-source rendering.
- Original AI-authored lesson scripts, Pillow typography and local FFmpeg/flite synthetic narration require no paid video or speech API. Optional providers may have usage charges or limits.
- Store only metadata and small artifacts in Git; keep video files in external storage/artifact storage, not the repository.

## Safety and rights

Use original or licensed assets and music. Do not scrape YouTube, fake engagement, evade upload limits, or reuse copyrighted works without permission. Add disclosure/labeling when synthetic or altered content policies require it.

## Status

- Production workflow `.github/workflows/shorts-production.yml` runs daily at 00:19 UTC (08:19 UTC+8), renders three original lesson drafts, and uploads a short-lived GitHub artifact. Manual workflow runs are available. A finite catalogue is replenished separately; rendering fails closed when exhausted rather than repeating lessons.
- Cloud rendering and CI tests have passed. The draft format is animated text cards with synthetic speech, not photorealistic generated footage.
- This repository is public: draft artifacts must contain only material safe to disclose. Never store credentials, personal channel analytics or private footage in commits or public artifacts.
- Deployment still requires a Google Cloud project, OAuth consent and channel-owner authorization, expected `YOUTUBE_CHANNEL_ID`, secure credentials, and explicit audience/privacy settings. Do not use the example OAuth web app as a production credential store. Live upload and analytics have not been tested or scheduled; no videos have been published.

## Batch operations (new)

- `python -m shorts_studio.operations batch --root output/production`: offline preflight, no API calls.
- `python -m shorts_studio.operations check-channel`: owner-authorized channel identity check, no upload.
- Explicit `--execute --approve-batch --privacy private` with a persistent private journal and first-time `--initialize` enables a controlled upload test after configuration. Retries only resumable chunks; after uncertain completion, stop and reconcile before further uploads. Duplicate lesson IDs are skipped; altered video bytes under an existing ID are refused.
- `python -m shorts_studio.operations feedback --state /private/shorts-state.json --report /private/feedback.json`: private report over the first seven complete Pacific reporting days for publicly uploaded videos, after allowing a reporting delay. Recommendations require at least three usable videos with 100 engaged views each. Recommendations are hypotheses; no automatic strategy or deletion is enabled.
- See [CONNECT_CHANNEL.md](CONNECT_CHANNEL.md) for official one-time authorization without deploying an additional web server. The live publish/feedback pipeline requires a private persistent state store, authorized OAuth credentials, owner approval and real end-to-end verification before scheduling. The public-repository production workflow remains draft-only.
