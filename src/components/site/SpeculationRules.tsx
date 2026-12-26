/**
 * Keyingi sahifani oldindan yuklash (Speculation Rules API, Chrome/Edge/Android). Saytdagi havolalar oddiy `<a>`,
 * har o'tish to'liq yuklanish edi; endi barmoq/sichqoncha havolaga tekkanda HTML kelib turadi.
 * Faqat `prefetch`: sahifa bajarilmaydi, shuning uchun tashrif va analitika ikki marta sanalmaydi.
 * Qo'llamaydigan brauzer (Safari) bu teglarni e'tiborsiz qoldiradi.
 */
const RULES = {
  prefetch: [
    {
      where: {
        and: [
          { href_matches: ['/uz', '/ru', '/en', '/uz/*', '/ru/*', '/en/*'] },
          { not: { selector_matches: '[target="_blank"], [download]' } },
        ],
      },
      eagerness: 'moderate',
    },
  ],
};

export function SpeculationRules() {
  return <script type="speculationrules" dangerouslySetInnerHTML={{ __html: JSON.stringify(RULES) }} />;
}
