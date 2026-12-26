'use client';

import { useState } from 'react';
import { calcMolds, modelName, sectionLabel } from '@/lib/catalogCore';
import { useModelLookup } from '@/lib/useModelLookup';
import type { Locale } from '@/lib/i18n';
import type { UiDictionary } from '@/lib/ui';
import type { PagesDictionary } from '@/lib/pages';
import { CONTACTS_2027 } from '@/lib/contacts2027';
import { submitLead } from '@/lib/leadSubmit';
import { useRequestList } from '@/lib/store/spsLists';
import { LeadFormError, checkLead, useRevealOnShow, type LeadError } from '@/components/site/LeadFeedback';

type ClientType = 'workshop' | 'dealer' | 'builder';
const MATERIALS: ('pp' | 'abs' | 'advice')[] = ['pp', 'abs', 'advice'];
/** `p.partners.countries` tartibida (uz/ru/en bir xil): telefon raqamini davlat kodi bilan o'qish uchun.
 * Audit 2026-11-02, 3.5-band: Ozarbayjon/Armaniston/Gruziya/Belarus qo'shildi (8 eksport davlati). */
const COUNTRY_DIALS: (string | undefined)[] = ['+998', '+7', '+7', '+996', '+992', '+994', '+374', '+995', '+375', '+93', undefined];

/**
 * Ulgurji formasi (Partners.dc.html, `#sorov`): mijoz turi, kompaniya, davlat,
 * kunlik hajm, material. Zayafka ro'yxatidagi modellar shu yerda ko'rinadi.
 */
/**
 * `phonePrefix` — eksport sahifasida telefon placeholder'i davlat kodi bilan (+7, +375…).
 * `defaultCountry` — eksport (geo) sahifasida davlat oldindan tanlanadi; ro'yxatda bo'lmasa
 * (masalan Belarus) oxirgi variant ("Boshqa") tanlanadi.
 */
export function PartnersForm({
  lang,
  defaultCountry,
  phonePrefix,
  t,
  p,
}: {
  lang: Locale;
  defaultCountry?: string;
  phonePrefix?: string;
  t: UiDictionary;
  /** Faqat kerakli bo'limlar — audit 2026-11-02, 3.4-band (izoh: ModelClient.tsx). */
  p: Pick<PagesDictionary, 'model' | 'partners' | 'request'>;
}) {
  const list = useRequestList();
  const [clientType, setClientType] = useState<ClientType>('workshop');
  const [name, setName] = useState('');
  const [company, setCompany] = useState('');
  const countryList = p.partners.countries;
  const [country, setCountry] = useState(
    !defaultCountry
      ? countryList[0]
      : countryList.includes(defaultCountry)
        ? defaultCountry
        : countryList[countryList.length - 1],
  );
  const [phone, setPhone] = useState('');
  const [volume, setVolume] = useState('');
  const [material, setMaterial] = useState(0);
  const [message, setMessage] = useState('');
  const [state, setState] = useState<'idle' | 'sending' | 'ok' | 'error'>('idle');
  const [requestId, setRequestId] = useState('');
  const [error, setError] = useState<LeadError>('');
  const okRef = useRevealOnShow<HTMLDivElement>(state === 'ok');

  // Katalog kechiktirib yuklanadi (useModelLookup) — hamkorlik sahifasining birinchi JS'iga kirmaydi.
  const lookup = useModelLookup(list.items.length > 0);
  const loading = !lookup && list.items.length > 0;
  const items = lookup
    ? list.items.flatMap((i) => {
        const m = lookup(i.slug);
        return m ? [{ item: i, model: m }] : [];
      })
    : [];

  // Eksport sahifasida ro'yxatda yo'q davlat ("Boshqa") tanlangan bo'lsa — sahifa davlatining kodi.
  const countryIdx = countryList.indexOf(country);
  const dial = COUNTRY_DIALS[countryIdx] ?? (country === countryList[countryList.length - 1] ? phonePrefix : undefined);

  const send = async (e: React.FormEvent) => {
    e.preventDefault();
    // Katalog hali yuklanmagan — ro'yxatsiz zayafka ketib, saqlangan modellar o'chib ketmasin.
    if (loading) return;
    const invalid = checkLead(name, phone, dial);
    if (invalid) {
      setError(invalid);
      setState('error');
      return;
    }
    setError('');
    setState('sending');
    const res = await submitLead({
      type: 'partners',
      clientType,
      name,
      phone,
      dial,
      company: company || undefined,
      country: country || undefined,
      volumeM2: Number(String(volume).replace(',', '.')) || undefined,
      material: MATERIALS[material],
      message: message || undefined,
      lang,
      items: items.map(({ item, model }) => ({
        slug: item.slug,
        code: model.code,
        m2: item.m2 ?? (calcMolds(model, 100) ? 100 : undefined),
      })),
    });
    if (res.ok) {
      setRequestId(res.requestId ?? '');
      setState('ok');
    } else {
      setError(res.error || 'network');
      setState('error');
    }
  };

  if (state === 'ok') {
    return (
      <div className="pt-form lead-ok" style={{ display: 'flex', flexDirection: 'column', gap: 12 }} role="status" tabIndex={-1} ref={okRef}>
        <b style={{ font: '600 24px/30px var(--font-sans)' }}>{p.partners.sentTitle}</b>
        <p className="body muted" style={{ margin: 0 }}>
          {p.partners.sentText}
        </p>
        {requestId ? (
          <span className="mono" style={{ fontSize: 13 }}>
            {p.request.requestId} {requestId}
          </span>
        ) : null}
        <a className="sps-btn sps-btn--outline" href={`/${lang}/catalog`}>
          {p.request.backToCatalog}
        </a>
      </div>
    );
  }

  return (
    <form className="sps-form pt-form" onSubmit={send} noValidate>
      <div>
        <span className="sps-label" id="pt-client-type">
          {p.partners.formClientType}
        </span>
        <div className="sps-seg" style={{ marginTop: 6, flexWrap: 'wrap' }} role="radiogroup" aria-labelledby="pt-client-type">
          {(['workshop', 'dealer', 'builder'] as ClientType[]).map((k) => (
            <label key={k}>
              <input type="radio" name="pt-client" checked={clientType === k} onChange={() => setClientType(k)} />
              {p.partners.clientTypes[k]}
            </label>
          ))}
        </div>
      </div>

      <div className="sps-form__row">
        <div className="sps-field">
          <label className="sps-label" htmlFor="p-name">
            {p.partners.name}
          </label>
          <input
            className="sps-input ym-disable-keys"
            id="p-name"
            autoComplete="name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            aria-invalid={error === 'name' || undefined}
            placeholder={p.request.namePlaceholder}
            required
            minLength={2}
            maxLength={120}
          />
        </div>
        <div className="sps-field">
          <label className="sps-label" htmlFor="p-company">
            {p.partners.company}
          </label>
          <input
            className="sps-input ym-disable-keys"
            id="p-company"
            autoComplete="organization"
            value={company}
            onChange={(e) => setCompany(e.target.value)}
            placeholder={p.partners.companyPlaceholder}
            maxLength={160}
          />
        </div>
      </div>

      <div className="sps-form__row">
        <div className="sps-field">
          <label className="sps-label" htmlFor="p-country">
            {p.partners.country}
          </label>
          <select className="sps-input ym-disable-keys" id="p-country" value={country} onChange={(e) => setCountry(e.target.value)}>
            {p.partners.countries.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>
        <div className="sps-field">
          <label className="sps-label" htmlFor="p-phone">
            {p.partners.phone}
          </label>
          <input
            className="sps-input ym-disable-keys"
            id="p-phone"
            type="tel"
            autoComplete="tel"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            aria-invalid={error === 'bad_phone' || undefined}
            placeholder={dial ?? phonePrefix ?? p.request.phonePlaceholder}
            required
            minLength={7}
          />
        </div>
      </div>

      <div className="sps-form__row">
        <div className="sps-field">
          <label className="sps-label" htmlFor="p-vol">
            {p.partners.volume}
          </label>
          <input
            className="sps-input mono ym-disable-keys"
            id="p-vol"
            inputMode="decimal"
            value={volume}
            onChange={(e) => setVolume(e.target.value.replace(/[^\d.,]/g, ''))}
            placeholder={p.partners.volumePlaceholder}
          />
        </div>
        <div className="sps-field">
          <label className="sps-label" htmlFor="p-mat">
            {p.partners.material}
          </label>
          <select className="sps-input ym-disable-keys" id="p-mat" value={material} onChange={(e) => setMaterial(Number(e.target.value))}>
            {p.partners.materials.map((m, i) => (
              <option key={m} value={i}>
                {m}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="sps-field">
        <label className="sps-label" htmlFor="p-msg">
          {p.partners.message}
        </label>
        <textarea
          className="sps-textarea ym-disable-keys"
          id="p-msg"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder={p.partners.messagePlaceholder}
          maxLength={2000}
        />
      </div>

      <input
        type="text"
        name="website"
        tabIndex={-1}
        autoComplete="off"
        aria-hidden="true"
        value=""
        onChange={() => {}}
        style={{ position: 'absolute', left: '-9999px', width: 1, height: 1 }}
      />

      <div className="row" style={{ justifyContent: 'space-between' }}>
        <span className="sps-help">{p.partners.responseTime}</span>
        <button className="sps-btn sps-btn--primary sps-btn--lg" type="submit" disabled={state === 'sending' || loading}>
          {state === 'sending' ? t.catalog.formSending : p.partners.submit}
        </button>
      </div>
      {state === 'error' && error ? <LeadFormError lang={lang} error={error} /> : null}
      <p className="small muted" style={{ margin: 0 }}>
        {p.request.direct} <span className="mono">{CONTACTS_2027.mainPhone}</span> · Telegram {CONTACTS_2027.telegramHandle}
      </p>

      {items.length ? (
        <div className="pt-list">
          <span className="sps-label">
            {p.partners.formListLabel} · {items.length}
          </span>
          {items.map(({ item, model }) => (
            <div className="pt-list-row" key={item.slug}>
              <span className="mono" style={{ fontSize: 14 }}>
                {model.code ? `№ ${model.code} ` : ''}
                {modelName(model, lang)}
              </span>
              <span className="mono muted" style={{ fontSize: 13 }}>
                {item.m2 ? `${item.m2} ${p.model.leadPerDay}` : sectionLabel(model.section, lang)}
              </span>
            </div>
          ))}
        </div>
      ) : null}
    </form>
  );
}
