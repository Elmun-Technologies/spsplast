'use client';

import dynamic from 'next/dynamic';
import { useCallback, useEffect, useRef, useState } from 'react';
import type { Locale } from '@/lib/i18n';
import { trackEvent } from '@/lib/analytics';
import { Icon } from '@/components/site/icons';

const AssistantPanel = dynamic(() => import('./AssistantPanel'), { ssr: false });

/**
 * Har sahifadagi suzuvchi tugma. Sahifa JS'iga faqat shu kichik qobiq kiradi: oyna birinchi bosishda, ovoz
 * kutubxonasi birinchi savolda yuklanadi. JS yuklanmasa yoki o'chirilsa — bu oddiy WhatsApp havolasi.
 */
export function AssistantFab({ lang, label, waHref }: { lang: Locale; label: string; waHref: string }) {
  const [open, setOpen] = useState(false);
  const fab = useRef<HTMLAnchorElement>(null);
  const close = useCallback(() => {
    setOpen(false);
    requestAnimationFrame(() => fab.current?.focus());
  }, []);
  useEffect(() => {
    document.body.classList.toggle('as-open', open);
    return () => document.body.classList.remove('as-open');
  }, [open]);
  return (
    <>
      <a
        ref={fab}
        className="wa-fab"
        href={waHref}
        target="_blank"
        rel="noopener noreferrer"
        role="button"
        aria-expanded={open}
        aria-haspopup="dialog"
        hidden={open}
        onClick={(e) => {
          if (e.metaKey || e.ctrlKey || e.shiftKey) return;
          e.preventDefault();
          setOpen(true);
          trackEvent('assistant_open');
        }}
        onKeyDown={(e) => {
          if (e.key !== ' ') return;
          e.preventDefault();
          setOpen(true);
        }}
      >
        <Icon.whatsapp width={24} height={24} strokeWidth={1.75} aria-hidden="true" />
        <span>{label}</span>
      </a>
      {open ? <AssistantPanel lang={lang} onClose={close} waHref={waHref} /> : null}
    </>
  );
}
