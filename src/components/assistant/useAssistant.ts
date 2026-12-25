'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import type { Conversation, PartialOptions } from '@elevenlabs/client';
import type { Locale } from '@/lib/i18n';
import type { ProductCard, SearchArgs } from '@/lib/assistant/search';
import { ASSISTANT_AGENT_ID, VOICE_ASSETS } from '@/lib/assistant/config';
import { trackEvent } from '@/lib/analytics';
import { ASSISTANT_PAGES, ASSISTANT_TEXT, type AssistantText } from './text';

export type LeadDraft = { name: string; phone: string; message: string; m2?: number; items: { slug: string; code: string | null; name: string }[] };
export type Item =
  | { id: number; kind: 'user' | 'bot' | 'info'; text: string }
  | { id: number; kind: 'cards'; cards: ProductCard[] }
  | { id: number; kind: 'page'; label: string; href: string }
  | { id: number; kind: 'lead'; draft: LeadDraft; sent?: string }
  | { id: number; kind: 'failed'; text: string };
type NewItem = Item extends infer T ? (T extends Item ? Omit<T, 'id'> : never) : never;

export type Phase = 'idle' | 'connecting' | 'text' | 'voice';

/** Kutubxona turlari ro'yxatida `uz` hali yo'q, xizmatning o'zi qo'llaydi (2026-12-25 da sinalgan). */
type Language = NonNullable<NonNullable<NonNullable<PartialOptions['overrides']>['agent']>['language']>;

const STORE = 'sps_assistant';
const MAX_ITEMS = 60;
/** Matnli suhbat shuncha jim tursa ulanish yopiladi (bir vaqtdagi suhbatlar soni cheklangan); keyingi savolda davom etadi. */
const TEXT_IDLE_MS = 75_000;
/** Bitta tashrifda yuboriladigan xabarlar chegarasi — agent hisobini suiiste'moldan saqlaydi. */
const MAX_SENT = 60;

/** Agent oddiy apostrof yozadi; saytda o‘/g‘ va tutuq belgisi to'g'ri ko'rinsin. */
const typo = (v: string) => v.replace(/([oOgG])'(?=\p{L}|$)/gu, '$1‘').replace(/'/g, '’');

function restore(): Item[] {
  try {
    const raw = JSON.parse(sessionStorage.getItem(STORE) || '[]') as Item[];
    return Array.isArray(raw) ? raw.filter((x) => x && typeof x.id === 'number' && x.kind !== 'failed') : [];
  } catch {
    return [];
  }
}

export function useAssistant(lang: Locale) {
  const t = ASSISTANT_TEXT[lang];
  const [items, setItems] = useState<Item[]>(restore);
  const [phase, setPhase] = useState<Phase>('idle');
  const [speaking, setSpeaking] = useState(false);
  const [waiting, setWaiting] = useState(false);
  const [muted, setMuted] = useState(false);

  const list = useRef(items);
  const nextId = useRef(items.reduce((n, x) => Math.max(n, x.id), 0) + 1);
  const conv = useRef<Conversation | null>(null);
  const mode = useRef<'text' | 'voice' | null>(null);
  /** Har yangi ulanish raqami: eski ulanishning kech kelgan voqealari e'tiborsiz qoladi. */
  const run = useRef(0);
  const sent = useRef(0);
  const typed = useRef('');
  const idle = useRef<ReturnType<typeof setTimeout>>(undefined);

  const commit = useCallback((next: Item[]) => {
    list.current = next.slice(-MAX_ITEMS);
    setItems(list.current);
    try {
      sessionStorage.setItem(STORE, JSON.stringify(list.current));
    } catch {
      /* xotira yopiq — suhbat faqat shu sahifada */
    }
  }, []);
  const add = useCallback((item: NewItem) => commit([...list.current, { ...item, id: nextId.current++ } as Item]), [commit]);

  const stop = useCallback(async () => {
    run.current += 1;
    clearTimeout(idle.current);
    const c = conv.current;
    conv.current = null;
    mode.current = null;
    setPhase('idle');
    setSpeaking(false);
    setWaiting(false);
    setMuted(false);
    await c?.endSession().catch(() => {});
  }, []);

  const touch = useCallback(() => {
    clearTimeout(idle.current);
    if (mode.current === 'text') idle.current = setTimeout(() => void stop(), TEXT_IDLE_MS);
  }, [stop]);

  const connect = useCallback(
    async (want: 'text' | 'voice'): Promise<Conversation | null> => {
      if (conv.current && mode.current === want) return conv.current;
      // Avvalgi suhbat mazmuni yangi ulanishga beriladi — mijoz boshidan tushuntirmaydi.
      const before = list.current
        .flatMap((x) => (x.kind === 'user' ? [`Visitor: ${x.text}`] : x.kind === 'bot' ? [`Assistant: ${x.text}`] : x.kind === 'cards' ? [`(shown: ${x.cards.map((c) => `${c.name} [${c.slug}] ${c.sub}`).join('; ')})`] : x.kind === 'lead' && x.sent ? ['(the visitor sent a request)'] : []));
      if (want === 'text' && before.length && list.current.at(-1)?.kind === 'user') before.pop();
      await stop();
      const mine = ++run.current;
      const live = () => run.current === mine;
      setPhase('connecting');

      const clientTools = {
        mahsulot_qidir: async (args: SearchArgs) => {
          const [{ searchModels, modelFacts, toCard }, { getModels, getReadyModels }] = await Promise.all([import('@/lib/assistant/search'), import('@/lib/catalog2027')]);
          const found = searchModels([...getModels(), ...getReadyModels()], args || {});
          const shown = found.slice(0, 6);
          if (live() && shown.length) add({ kind: 'cards', cards: shown.map((m) => toCard(m, lang)) });
          return JSON.stringify({ found: found.length, shown_on_screen: shown.map((m) => modelFacts(m, lang)) });
        },
        sahifa_och: ({ sahifa }: { sahifa: keyof AssistantText['pages'] }) => {
          const path = ASSISTANT_PAGES[sahifa];
          if (!path) return 'Unknown page.';
          if (live()) add({ kind: 'page', label: t.pages[sahifa], href: `/${lang}${path}` });
          return 'A button for this page is on screen.';
        },
        zayafka_formasi: async (a: { ism?: string; telefon?: string; izoh?: string; mahsulotlar?: string; kunlik_m2?: number }) => {
          const { getModelBySlug } = await import('@/lib/catalog2027');
          const { modelName } = await import('@/lib/catalogCore');
          const models = String(a.mahsulotlar || '').split(',').map((s) => getModelBySlug(s.trim())).filter((m) => m !== undefined);
          // Mahsulot sahifasida «bu qancha turadi?» desa — zayafkaga shu mahsulot yoziladi
          const here = getModelBySlug(window.location.pathname.split('/').filter(Boolean).at(-1) || '');
          if (!models.length && here) models.push(here);
          const draft: LeadDraft = {
            name: String(a.ism || '').slice(0, 120),
            phone: String(a.telefon || '').slice(0, 32),
            message: String(a.izoh || '').slice(0, 1000),
            m2: Number(a.kunlik_m2) > 0 ? Number(a.kunlik_m2) : undefined,
            items: models.map((m) => ({ slug: m.slug, code: m.code, name: modelName(m, lang) })),
          };
          // Yuborilmagan eski forma o'rniga yangisi: ekranda bitta forma turadi.
          if (live()) commit([...list.current.filter((x) => !(x.kind === 'lead' && !x.sent)), { id: nextId.current++, kind: 'lead', draft }]);
          return 'The request form is on screen, prefilled. It is NOT sent: the visitor must check the phone number and press the send button.';
        },
      };

      try {
        const { Conversation: Client } = await import('@elevenlabs/client');
        if (!live()) return null;
        const c = await Client.startSession({
          agentId: ASSISTANT_AGENT_ID,
          connectionType: 'websocket',
          textOnly: want === 'text',
          overrides: {
            agent: { language: lang as Language, ...(want === 'text' || before.length ? { firstMessage: '' } : {}) },
            conversation: { textOnly: want === 'text' },
          },
          workletPaths: { rawAudioProcessor: `${VOICE_ASSETS}/rawAudioProcessor.js`, audioConcatProcessor: `${VOICE_ASSETS}/audioConcatProcessor.js` },
          libsampleratePath: `${VOICE_ASSETS}/libsamplerate.worklet.js`,
          clientTools,
          onMessage: ({ message, role }) => {
            const text = message.trim();
            if (!live() || !text) return;
            if (role === 'user') {
              if (text === typed.current) typed.current = '';
              else add({ kind: 'user', text });
              setWaiting(true);
            } else {
              setWaiting(false);
              add({ kind: 'bot', text: typo(text) });
            }
            touch();
          },
          onAgentResponseCorrection: ({ original_agent_response, corrected_agent_response }) => {
            // Mijoz gapini bo'lsa, ekranda faqat aytib ulgurilgan qismi qoladi.
            if (!live()) return;
            const i = list.current.findLastIndex((x) => x.kind === 'bot' && x.text === typo(original_agent_response.trim()));
            const text = typo(corrected_agent_response.trim());
            if (i >= 0) commit(text ? list.current.map((x, k) => (k === i ? ({ ...x, text } as Item) : x)) : list.current.filter((_, k) => k !== i));
          },
          onModeChange: ({ mode: m }) => live() && setSpeaking(m === 'speaking'),
          onDisconnect: (d) => {
            if (!live()) return;
            const unanswered = d.reason === 'error' && list.current.at(-1)?.kind === 'user';
            void stop();
            if (unanswered) add({ kind: 'failed', text: t.failed });
          },
        });
        if (!live()) {
          await c.endSession().catch(() => {});
          return null;
        }
        conv.current = c;
        mode.current = want;
        setPhase(want);
        const h1 = document.querySelector('main h1')?.textContent?.trim();
        c.sendContextualUpdate(
          [
            want === 'text' ? 'This is a TEXT chat: write numbers as digits.' : 'This is a VOICE conversation: say numbers as words, keep answers short.',
            `Website language: ${lang}. The visitor is on the page: ${h1 || document.title} (${window.location.pathname}).`,
            before.length ? `Earlier in this conversation:\n${before.join('\n').slice(-4000)}` : '',
          ].filter(Boolean).join('\n'),
        );
        touch();
        return c;
      } catch (err) {
        if (!live()) return null;
        await stop();
        const name = err instanceof Error ? err.name : '';
        if (want === 'voice' && (name === 'NotAllowedError' || name === 'SecurityError')) add({ kind: 'info', text: t.micDenied });
        else if (want === 'voice' && (name === 'NotFoundError' || name === 'NotReadableError' || !navigator.mediaDevices)) add({ kind: 'info', text: t.micMissing });
        else add({ kind: 'failed', text: t.failed });
        trackEvent('assistant_failed', { mode: want });
        return null;
      }
    },
    [add, commit, lang, stop, t, touch],
  );

  const send = useCallback(
    async (raw: string) => {
      const text = raw.trim().slice(0, 600);
      if (!text) return;
      add({ kind: 'user', text });
      if (++sent.current > MAX_SENT) {
        add({ kind: 'failed', text: t.failed });
        return;
      }
      if (sent.current === 1) trackEvent('assistant_question', { mode: mode.current || 'text' });
      setWaiting(true);
      const c = await connect(mode.current === 'voice' ? 'voice' : 'text');
      if (!c) return;
      typed.current = text;
      setWaiting(true);
      c.sendUserMessage(text);
      touch();
    },
    [add, connect, t, touch],
  );

  const talk = useCallback(async () => {
    trackEvent('assistant_voice');
    await connect('voice');
  }, [connect]);

  const toggleMute = useCallback(() => {
    setMuted((m) => {
      conv.current?.setMicMuted(!m);
      return !m;
    });
  }, []);

  const leadSent = useCallback(
    (id: number, requestId: string) => {
      commit(list.current.map((x) => (x.id === id && x.kind === 'lead' ? { ...x, sent: requestId || 'ok' } : x)));
      if (conv.current) conv.current.sendContextualUpdate('The visitor pressed the send button: the request has been sent to the sales manager.');
    },
    [commit],
  );

  const clear = useCallback(() => {
    void stop();
    commit([]);
  }, [commit, stop]);

  useEffect(() => () => void stop(), [stop]);

  return { t, items, phase, speaking, waiting, muted, send, talk, stop, toggleMute, leadSent, clear };
}
