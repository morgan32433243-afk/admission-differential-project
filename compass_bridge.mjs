// Reads the tool catalogue of Clinical Compass and runs one calculation. All forms and formulas stay in Compass.
// stdin: {"list": true}                    → [{group, id, title, desc, fields}]
//        {"tool": "<id>", "values": {...}} → {steps, warnings, metrics}
import { registerHooks } from 'node:module';
import { readdirSync } from 'node:fs';
const DIST = new URL(`file://${process.env.COMPASS_DIST || '/Users/morgan/clinical-compass-v1/dist'}/`);
const EXTRA = { pe: ['sbp'], perc: ['sbp'] }; // read by the engine for its low-pressure warning, absent from the site's form
const UI = 'calculator-ui.mjs', groups = globalThis.__compassGroups = [];
// Each *-ui.mjs hands its forms and engine to mountCalculators(); collect them instead of drawing a page.
registerHooks({ load: (url, context, next) => url === new URL(UI, DIST).href
  ? { format: 'module', shortCircuit: true, source: 'export const mountCalculators = g => globalThis.__compassGroups.push(g);' }
  : next(url, context) });
globalThis.document = { querySelector: () => null, querySelectorAll: () => [], getElementById: () => null };
let data = '';
for await (const chunk of process.stdin) data += chunk;
try {
  const request = JSON.parse(data);
  for (const f of readdirSync(DIST).sort()) if (f.endsWith('-ui.mjs') && f !== UI) await import(new URL(f, DIST));
  if (request.list) {
    process.stdout.write(JSON.stringify(groups.flatMap(g => g.configs.map(c => ({ group: g.hostId, id: c.id, title: c.title, desc: c.desc, fields: c.fields })))));
  } else {
    const group = groups.find(g => g.configs.some(c => c.id === request.tool));
    if (!group) throw new Error('未知工具');
    const { fields } = group.configs.find(c => c.id === request.tool);
    const values = request.values;
    if (!values || Object.keys(values).some(k => !fields.some(f => f.key === k) && !EXTRA[request.tool]?.includes(k))) throw new Error('無效欄位');
    // Same shape as the site's form: an empty field is '', an unticked box is absent.
    const form = { ...values, ...Object.fromEntries(fields.filter(f => !f.checkbox || values[f.key] === 'yes').map(f => [f.key, values[f.key] ?? ''])) };
    const result = group.calculate(request.tool, form);
    if (result.errors?.length) throw new Error(result.errors.join('；'));
    process.stdout.write(JSON.stringify({ steps: result.steps, warnings: result.warnings, metrics: result.metrics }));
  }
} catch (err) { process.stderr.write(String(err.message)); process.exitCode = 1; }
