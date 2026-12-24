import type { Locale } from '@/lib/i18n';
import { getUi } from '@/lib/ui';
import { CONTACTS_2027 } from '@/lib/contacts2027';
import { ASSISTANT_ON } from '@/lib/assistant/config';
import { AssistantFab } from '@/components/assistant/AssistantFab';
import { Icon } from './icons';

/**
 * Suzuvchi yashil tugma. 2026-12-25 dan (egasi): AI yordamchini ochadi — matn va ovoz. WhatsApp yo'qolmadi: tugma JS'siz
 * hamon tayyor matnli wa.me havolasi, yordamchi javob bera olmasa ham WhatsApp va qo'ng'iroq taklif qilinadi.
 * `NEXT_PUBLIC_ASSISTANT=off` — avvalgidek faqat WhatsApp (faqat telefonda ko'rinadi).
 */
export function MessengerFab({ lang }: { lang: Locale }) {
  const t = getUi(lang).menu;
  const href = `${CONTACTS_2027.whatsappUrl}?text=${encodeURIComponent(t.waText)}`;
  if (ASSISTANT_ON) return <AssistantFab lang={lang} label={t.assistant} waHref={href} />;
  return (
    <a className="wa-fab wa-fab--plain" href={href} target="_blank" rel="noopener noreferrer" aria-label={t.waWrite}>
      <Icon.whatsapp width={26} height={26} strokeWidth={1.75} aria-hidden="true" />
    </a>
  );
}
