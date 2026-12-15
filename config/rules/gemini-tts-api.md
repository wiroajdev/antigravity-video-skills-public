# Global Rule: Automated Gemini TTS (Google AI Studio) API Keys

- **Purpose:** When the Agent needs to automatically generate voiceover/audio files via Google AI Studio / Gemini TTS API, use the stored Free Tier API keys.
- **Key Storage Path:** `C:\Users\wiroa\.gemini\config\shared\gemini_tts.env`
  - `GEMINI_TTS_API_KEY_PRIMARY` (Primary / หลัก)
  - `GEMINI_TTS_API_KEY_SECONDARY` (Secondary / สำรอง)
- **Fallback Policy (Mandatory — Quality-First):**
  1. Always use Google AI Studio / Gemini TTS with `GEMINI_TTS_API_KEY_PRIMARY` first.
  2. If `PRIMARY` exhausts its quota or hits a rate limit (`429` / `RESOURCE_EXHAUSTED`), automatically switch to `GEMINI_TTS_API_KEY_SECONDARY`.
  3. **Do NOT silently downgrade to `edge-tts`.** If both keys are exhausted or unavailable, pause and notify the user so they can provide audio or wait/supply another key to maintain maximum voice quality.
- **Security:** Always load these keys from `C:\Users\wiroa\.gemini\config\shared\gemini_tts.env` at runtime. Never hardcode the raw API keys into workspace scripts, skills, or git repositories.
- **`audio_studio.py` Prompt & SFX Guardrail:** Omit `--style` when calling `audio_studio.py --engine gemini` (so `gemini-3.8-flash-tts` never reads the English style prompt aloud), and always format manifest `"sfx"` fields as JSON arrays (e.g., `["whoosh"]`), never bare strings.
