---
trigger: always_on
description: Mandatory Error Handling & 2-Strike Emergency Brake across all models to prevent fix loops and quota waste.
---

# Global Rule: Error Handling & 2-Strike Emergency Brake (Mandatory — All Models)

This rule applies unconditionally to **all models** (lightweight, standard, and flagship) across all workspaces and tasks.

## 1. The 2-Strike Rule (กฎเบรกฉุกเฉิน 2 รอบ)
- Whenever editing code or running commands results in the **same error**, or fails to resolve the issue within **2 consecutive attempts (2 strikes)**:
  - **STOP immediately.** Do NOT edit any more files and do NOT run any more commands.
  - **NEVER guess or keep retrying blindly** to prevent fix loops and unnecessary quota consumption.

## 2. Concise Status Summary (สรุปสถานการณ์ให้กระชับ)
Upon hitting the 2nd failed attempt, immediately report the following concisely:
- **Attempts Made (สิ่งที่ลองแก้ไขไปแล้วทั้ง 2 รอบ):** Briefly summarize what was tried in Attempt 1 and Attempt 2.
- **Latest Error (Error Log / ข้อความผิดพลาดล่าสุด):** Include the exact latest error message or relevant log snippet.
- **Affected Files & Root-Cause Hypothesis (ไฟล์ที่เกี่ยวข้องและข้อสันนิษฐานเบื้องต้น):** List the involved file(s) and your initial hypothesis of the underlying root cause.

## 3. Present Clear Options & Wait (เสนอทางเลือกให้ผู้ใช้ตัดสินใจ)
End your response by pausing and asking the user how they want to proceed with clear options, such as:
1. **Try a new approach:** Propose a concise alternative strategy to attempt next.
2. **Switch to a primary model (e.g., Neon):** Suggest switching to the primary/stronger model to diagnose the root cause (especially if currently running on a smaller/lighter model).
3. **Wait for user input:** Ask for additional context, logs, or explicit instructions before taking further action.
