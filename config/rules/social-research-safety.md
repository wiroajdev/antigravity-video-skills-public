# Global Rule: Social Media & Web Research Safety

- **No Automated Social Login / No OpenCLI by Default:** Do NOT use `opencli` and do NOT log into Social Media accounts (Facebook, X/Twitter, Reddit, Instagram, TikTok, etc.) via automated tools or browser sessions unless the user explicitly instructs to do so for a specific case, in order to avoid account restrictions or bans.
- **Public & Zero-Login Research First:**
  - Use **`last30days`** (global skill, Safe Mode — `browser cookies: off`) for 30-day multi-source trend discovery, YouTube/Podcast transcripts & top comments (`yt-dlp`), Hacker News, Polymarket, GitHub, Patents, and Jobs signals. Never enable `--allow-browser-cookies` or `--reddit-session` unless the user explicitly approves.
  - Use **`agent-reach`** only for zero-login channels (e.g., YouTube transcripts/metadata, GitHub, Web articles, V2EX).
  - For discussions, trends, and sentiment on strict Social Media platforms (Reddit, X/Twitter, Facebook, Instagram), use **`search_web`** as the primary tool, and use the **unauthenticated Browser Agent** only for publicly accessible pages.
