# Global Rule: Google Flow (`gflow`) Multi-Profile Failover & Account Safety (Mode A)

Applies whenever using Google Flow via `gflow` MCP tools (or CLI) across all workspaces and video/image skills.

## 1. Dynamic Profile Discovery (No Hardcoding)
- Never hardcode profile names or profile counts; discover available profiles dynamically (via `gflow_get_credits(all_profiles=true)` or `gflow auth list --json`) so newly added backup profiles are automatically recognized.
- Never run two concurrent `gflow` jobs against the same profile (`ProfileLockedError`).

## 2. Video Generation & Credit-Spending Calls (Check First + Confirm)
- Before starting any credit-spending generation (`gflow_generate_video`, `gflow_extend_video`, `gflow_edit_video`, `gflow_movie_run`, `4k` upscale):
  1. Call `gflow_get_credits(all_profiles=true)` (spends 0 credits) to inspect all saved profiles' session status and remaining Flow credits.
  2. Automatically skip profiles with `0` / insufficient credits or expired/revoked sessions.
  3. Present the selected healthy profile (with its remaining credits) and ask the user to confirm before submitting any credit-spending job.
  4. If all profiles are out of credits or unusable, stop immediately and report the full status.

### 2.1 Mandatory Auto vs. Manual Prompt Choice
- Before submitting any credit-spending video job via `gflow`, **ALWAYS ask the user first** whether they want:
  1. **Auto via `gflow` MCP** (explicitly naming the selected profile and estimated credits), OR
  2. **Ready-to-copy Prompts** so the user can generate manually on `flow.google.com` using other accounts they manage.

## 3. Image Generation & Zero-Credit Calls (Auto-Failover — Mode A)
- Start with the current `default` profile (or the last known healthy profile in the session).
- If a profile returns **`WafRejectionError`** (exit `10`), **`RateLimitError`** (exit `4`/`40`), **`InsufficientCreditsError`** (exit `37`), or **`AuthExpiredError`** (exit `3`/`8`):
  1. **STOP using that profile immediately — NEVER retry on the same profile** (retrying into a WAF/rate-limit block escalates per-profile WAF heat).
  2. Mark that profile as unavailable for the rest of the current session.
  3. Automatically fail over to the next available backup profile (passing `profile="<backup_name>"`) and continue until generation succeeds or all saved profiles have been tried.
  4. Report which profile succeeded (and which ones were skipped and why). If all profiles fail, stop and summarize per-profile errors without looping.

## 4. Anti-Double-Billing Guard
- Whenever any error envelope reports `charged: "maybe"` or `charged: "yes"`, **NEVER auto-resend or silently fail over** to re-generate the same billed job. Inspect the project / `gflow data list` first and report to the user.

## 5. IP-Level Sequential Pacing & Migrated Host Safety
- Run `gflow_generate_video` **sequentially (1 job at a time across the machine, even across different profiles)** — firing 2+ concurrent submits from the same IP triggers `PUBLIC_ERROR_UNUSUAL_ACTIVITY` (HTTP 403 WAF).
- After the first clip succeeds on a profile, pass its returned `flow_project_id` as `project` for subsequent clips on that profile.
- Omit `duration` when calling `veo_3_1_lite` on migrated Flow hosts that do not expose a duration selector.
