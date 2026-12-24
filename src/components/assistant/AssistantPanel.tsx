'use client';

import { useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import Image from 'next/image';
import type { Locale } from '@/lib/i18n';
import { CONTACTS_2027 } from '@/lib/contacts2027';
import { submitLead } from '@/lib/leadSubmit';
import { useUi } from '@/components/site/UiProvider';
import { Icon } from '@/components/site/icons';
import { LeadFormError, checkLead, type LeadError } from '@/components/site/LeadFeedback';
import { useAssistant, type Item, type LeadDraft } from './useAssistant';

const ico = { strokeWidth: 1.75, 'aria-hidden': true } as const;

/** Suhbat oynasi: kompyuterda pastki o'ng burchakda, telefonda butun ekran. Faqat tugma bosilganda yuklanadi. */
export default function AssistantPanel({ lang, onClose, waHref }: { lang: Locale; onClose: () => void; waHref: string }) {
  const a = useAssistant(lang);
  const { t, items, phase } = a;
  const [text, setText] = useState('');
  const log = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  const voice = phase === 'voice';

  useEffect(() => {
    // Telefonda klaviatura o'zi ochilib ketmasin.
    if (window.matchMedia('(min-width: 761px)').matches) input.current?.focus();
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [onClose]);

  useEffect(() => {
    log.current?.scrollTo({ top: log.current.scrollHeight });
  }, [items, a.waiting, phase]);

  const submit = () => {
    const v = text;
    setText('');
    void a.send(v);
  };
  const status = phase === 'connecting' ? t.connecting : a.muted ? t.muted : a.speaking ? t.speaking : t.listening;

  // Tugma footer ichida, oyna esa `body` da: footer o'z qatlami va qora fon ranglarini bermasin.
  return createPortal(
    <section className="as" role="dialog" aria-label={t.title}>
      <div className="as-head">
        <span className="as-mark"><Icon.whatsapp width={20} height={20} {...ico} /></span>
        <span className="as-ttl">
          <b>{t.title}</b>
          <span>{t.sub}</span>
        </span>
        {items.length ? (
          <button type="button" className="as-ib" aria-label={t.clear} title={t.clear} onClick={a.clear}><Icon.plus width={20} height={20} {...ico} /></button>
        ) : null}
        <button type="button" className="as-ib" aria-label={t.close} title={t.close} onClick={onClose}><Icon.close width={20} height={20} {...ico} /></button>
      </div>

      <div className="as-log" ref={log} role="log" aria-label={t.log} tabIndex={0}>
        <p className="as-msg as-msg--bot">{t.hello}</p>
        {items.length === 0 && phase === 'idle' ? (
          <div className="as-chips">
            {t.chips.map((c) => (
              <button key={c} type="button" onClick={() => void a.send(c)}>{c}</button>
            ))}
          </div>
        ) : null}
        {items.map((it) => <Row key={it.id} it={it} lang={lang} a={a} waHref={waHref} />)}
        {a.waiting || (phase === 'connecting' && items.length) ? (
          <p className="as-msg as-msg--bot as-dots" aria-label={t.thinking}><i /><i /><i /></p>
        ) : null}
      </div>

      {voice || (phase === 'connecting' && !a.waiting) ? (
        <div className={`as-voice${a.speaking ? ' is-speaking' : ''}${a.muted || phase === 'connecting' ? ' is-off' : ''}`}>
          <span className="as-bars" aria-hidden="true"><i /><i /><i /><i /><i /></span>
          <span role="status">{status}</span>
          <button type="button" className="as-ib" aria-pressed={a.muted} aria-label={a.muted ? t.unmute : t.mute} title={a.muted ? t.unmute : t.mute} onClick={a.toggleMute} disabled={!voice}>
            {a.muted ? <Icon.micOff width={20} height={20} {...ico} /> : <Icon.mic width={20} height={20} {...ico} />}
          </button>
          <button type="button" className="as-ib as-ib--stop" aria-label={t.stop} title={t.stop} onClick={() => void a.stop()}><Icon.stop width={16} height={16} fill="currentColor" {...ico} /></button>
        </div>
      ) : null}

      <form
        className="as-form"
        onSubmit={(e) => {
          e.preventDefault();
          submit();
        }}
      >
        <textarea
          ref={input}
          className="ym-disable-keys"
          rows={1}
          value={text}
          maxLength={600}
          placeholder={t.placeholder}
          aria-label={t.placeholder}
          enterKeyHint="send"
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
              e.preventDefault();
              submit();
            }
          }}
        />
        {text.trim() || voice ? (
          <button type="submit" className="as-go" aria-label={t.send} title={t.send} disabled={!text.trim()}><Icon.up width={22} height={22} {...ico} /></button>
        ) : (
          <button type="button" className="as-go as-go--mic" aria-label={t.talk} title={t.talk} disabled={phase === 'connecting'} onClick={() => void a.talk()}><Icon.mic width={22} height={22} {...ico} /></button>
        )}
      </form>
      <p className="as-note">
        {t.note} <a href={`/${lang}/privacy`}>{t.privacy}</a>
      </p>
    </section>,
    document.body,
  );
}

function Row({ it, lang, a, waHref }: { it: Item; lang: Locale; a: ReturnType<typeof useAssistant>; waHref: string }) {
  const { t } = a;
  if (it.kind === 'cards')
    return (
      <div className="as-cards">
        {it.cards.map((c) => (
          <a key={c.slug} href={c.href}>
            {c.img ? <Image quality={90} src={c.img} alt="" width={160} height={120} sizes="160px" /> : null}
            <b>{c.name}</b>
            <span>{c.sub}</span>
          </a>
        ))}
      </div>
    );
  if (it.kind === 'page')
    return (
      <a className="sps-btn sps-btn--outline sps-btn--sm as-page" href={it.href}>
        {it.label} <Icon.arrowRight width={16} height={16} {...ico} />
      </a>
    );
  if (it.kind === 'lead') return <LeadCard draft={it.draft} sent={it.sent} lang={lang} title={t.formTitle} help={t.formHelp} onSent={(rid) => a.leadSent(it.id, rid)} />;
  if (it.kind === 'failed')
    return (
      <div className="as-msg as-msg--bot" role="alert">
        {it.text}
        <span className="as-links">
          <a className="sps-btn sps-btn--outline sps-btn--sm" href={waHref} target="_blank" rel="noopener noreferrer">WhatsApp</a>
          <a className="sps-btn sps-btn--outline sps-btn--sm" href={`tel:${CONTACTS_2027.mainPhoneRaw}`}>{t.call}</a>
        </span>
      </div>
    );
  return <p className={`as-msg as-msg--${it.kind === 'user' ? 'user' : 'bot'}`} role={it.kind === 'info' ? 'status' : undefined}>{it.text}</p>;
}

/** Agent to'ldirib bergan zayafka: raqamni mijoz o'zi tekshiradi va o'zi yuboradi (ovozdan raqam xato eshitilishi mumkin). */
function LeadCard({ draft, sent, lang, title, help, onSent }: { draft: LeadDraft; sent?: string; lang: Locale; title: string; help: string; onSent: (requestId: string) => void }) {
  const c = useUi().catalog;
  const [name, setName] = useState(draft.name);
  const [phone, setPhone] = useState(draft.phone);
  const [message, setMessage] = useState(draft.message);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<LeadError>('');

  if (sent)
    return (
      <div className="as-lead as-lead--ok" role="status">
        <b>✓ {c.formOk}</b>
        {sent !== 'ok' ? <span className="mono">{sent}</span> : null}
        <span>{c.formOkText}</span>
      </div>
    );
  return (
    <form
      className="as-lead"
      noValidate
      onSubmit={async (e) => {
        e.preventDefault();
        const bad = checkLead(name, phone);
        if (bad) return setError(bad);
        setError('');
        setBusy(true);
        const res = await submitLead({
          type: draft.items.length > 1 ? 'list' : 'quick',
          name,
          phone,
          message: [message, '[AI yordamchi]'].filter(Boolean).join('\n'), // menejer qayerdan kelganini bilsin
          volumeM2: draft.m2,
          lang,
          items: draft.items.map(({ slug, code }) => ({ slug, code, m2: draft.m2 })),
        });
        setBusy(false);
        if (res.ok) onSent(res.requestId || '');
        else setError(res.error || 'network');
      }}
    >
      <b>{title}</b>
      {draft.items.length ? <span className="as-lead__items">{draft.items.map((x) => x.name).join(', ')}</span> : null}
      <input className="sps-input ym-disable-keys" value={name} onChange={(e) => setName(e.target.value)} placeholder={c.formName} aria-label={c.formName} autoComplete="name" maxLength={120} aria-invalid={error === 'name' || undefined} />
      <input className="sps-input ym-disable-keys" value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="+998" aria-label={c.formPhone} type="tel" inputMode="tel" autoComplete="tel" maxLength={32} aria-invalid={error === 'bad_phone' || undefined} />
      <textarea className="sps-textarea ym-disable-keys" value={message} onChange={(e) => setMessage(e.target.value)} aria-label={c.formNote} rows={3} maxLength={1000} />
      {error ? <LeadFormError lang={lang} error={error} /> : null}
      <button className="sps-btn sps-btn--primary" type="submit" disabled={busy}>{busy ? c.formSending : c.formSubmit}</button>
      <span className="as-lead__help">{help}</span>
    </form>
  );
}
