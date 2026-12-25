/**
 * AI yordamchi (2026-12-25, egasi): saytdagi yashil tugma — matn va ovoz bilan javob beradigan agent.
 * Agent ElevenLabs hisobida yashaydi («SPS sayt yordamchisi»); ID maxfiy emas — ochiq agent, lekin faqat
 * `spsplast.uz` (va lokal `localhost:3000`) manzilidan ulanadi, kunlik suhbatlar soni cheklangan.
 * Agent matni nusxasi: scripts/assistant/prompt.md, sozlamalari: docs/ASSISTANT.md.
 * O'chirish: Coolify env `NEXT_PUBLIC_ASSISTANT=off` + Redeploy — tugma yana oddiy WhatsApp havolasi bo'ladi.
 */
export const ASSISTANT_AGENT_ID = process.env.NEXT_PUBLIC_ASSISTANT_AGENT_ID || 'agent_6601mamr8w7ketj9h5j0n9pcjpgf';
export const ASSISTANT_ON = process.env.NEXT_PUBLIC_ASSISTANT !== 'off';

/** Ovoz kutubxonasining o'zimizda turadigan fayllari (CSP `script-src 'self'`); versiya paket bilan bir xil bo'lsin (test). */
export const VOICE_ASSETS = '/vendor/elevenlabs/1.45.0';
