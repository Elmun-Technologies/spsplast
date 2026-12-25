// src/components/lego/pieces.ts -> pieces.json (Python generator o'qiydi). `npm run 3d:lego` ning birinchi qadami.
import fs from 'node:fs';
import { PIECES } from '../../../src/components/lego/pieces.ts';

export const json = JSON.stringify(PIECES.map(({ id, cat, gw, gh, d }) => ({ id, cat, gw, gh, d })));
fs.writeFileSync(new URL('./pieces.json', import.meta.url), json);
