// Runs one allow-listed Clinical Compass calculation. All formulas stay in Compass.
// stdin: {"tool": "...", "values": {...}}  stdout: {"steps", "warnings", "metrics"}
const DIST = new URL(`file://${process.env.COMPASS_DIST || '/Users/morgan/clinical-compass-v1/dist'}/`);
const CHEST = ['chest-engine.mjs', 'calculateChest'], CARDIO = ['cardio-engine.mjs', 'calculateCardio'], GI = ['gi-engine.mjs', 'calculateGI'];
const TOOLS = {
  wells_pe: [...CHEST, 'pe', ['age', 'hr', 'sbp', 'unstable', 'dvt', 'likely', 'immobile', 'history', 'hemoptysis', 'cancer', 'dd', 'ddunit']],
  perc: [...CHEST, 'perc', ['lowrisk', 'roomair', 'unstable', 'age', 'hr', 'sbp', 'spo2', 'leg', 'hemoptysis', 'trauma', 'history', 'estrogen']],
  cap: [...CHEST, 'cap', ['age', 'confusion', 'bun', 'rr', 'sbp', 'dbp', 'ventilation', 'pressors', 'pf', 'multilobar', 'leukopenia', 'platelets', 'temp', 'fluids']],
  psi: ['chest-extension-engine.mjs', 'calculateChestExtension', 'psi', ['age', 'sex', 'nursing', 'neoplastic', 'liver', 'chf', 'cvd', 'renal', 'mental', 'rr', 'sbp', 'temp', 'hr', 'ph', 'bun', 'na', 'glucose', 'hct', 'pao2', 'spo2', 'effusion']],
  heart: [...CARDIO, 'heart', ['applicable', 'history', 'ecg', 'age', 'risks', 'atherosclerosis', 'troponin', 'uln']],
  timi: [...CARDIO, 'timi', ['applicable', 'age', 'risk3', 'stenosis', 'aspirin', 'angina', 'st', 'marker']],
  ugib: [...GI, 'ugib', ['age', 'sex', 'bun', 'hb', 'sbp', 'hr', 'melena', 'syncope', 'liver', 'failure', 'albumin', 'inr', 'mental']],
  bisap: [...GI, 'pancreas', ['within24', 'age', 'bun', 'gcs', 'sirs', 'effusion']],
};
let data = '';
for await (const chunk of process.stdin) data += chunk;
try {
  const { tool, values } = JSON.parse(data);
  if (!Object.hasOwn(TOOLS, tool)) throw new Error('未知工具');
  const [file, fn, id, fields] = TOOLS[tool];
  if (!values || Object.keys(values).some(k => !fields.includes(k))) throw new Error('無效欄位');
  const result = (await import(new URL(file, DIST)))[fn](id, values);
  if (result.errors?.length) throw new Error(result.errors.join('；'));
  process.stdout.write(JSON.stringify({ steps: result.steps, warnings: result.warnings, metrics: result.metrics }));
} catch (err) { process.stderr.write(String(err.message)); process.exitCode = 1; }
