// Synthetic-case prototype. Caller must confirm applicability; no automated selection.
import { calculateGI } from '/Users/morgan/clinical-compass-v1/dist/gi-engine.mjs';

let data = '';
for await (const chunk of process.stdin) data += chunk;
try {
  const request = JSON.parse(data);
  if (request.tool !== 'bisap' || request.confirmed_pancreatitis !== true || request.within24 !== true) throw new Error('需由醫師確認急性胰臟炎及入院24小時內資料。');
  const allowed = ['age', 'bun', 'gcs', 'sirs', 'effusion'];
  if (!request.values || Object.keys(request.values).some(k => !allowed.includes(k))) throw new Error('無效欄位');
  const result = calculateGI('pancreas', {...request.values, within24:'yes'});
  // Only BISAP; other pancreas outputs require additional patient data.
  const g = result.metrics.bisap;
  if (!g) throw new Error('羅盤未返回 BISAP');
  process.stdout.write(JSON.stringify({tool:'BISAP', purpose:'已診斷急性胰臟炎之預後風險評估，非診斷工具', inputs:request.values, score:g, warnings:result.warnings, source:'Clinical Compass gi-engine.mjs，原工具來源待核查', clinical_validation:'未經臨床驗證'}));
} catch (err) { process.stderr.write(String(err.message)); process.exitCode = 1; }
