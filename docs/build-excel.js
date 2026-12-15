// 테스트 케이스 엑셀 생성: TC별 시트(원본 캡처와 같은 형식) + 수행 결과 요약 + 자동화 선정 결과
// 데이터는 tc-data.js 하나에서 읽는다 (PDF와 공통)
const path = require('path');
const ExcelJS = require('exceljs');
const { ENV, TCS, AUTO, RESULTS, ISSUES, verdictOf } = require('./tc-data');

const FONT = { name: '맑은 고딕', size: 9 };
const fill = (argb) => ({ type: 'pattern', pattern: 'solid', fgColor: { argb } });
const GRAY = fill('FFD9D9D9');
const BORDER = { top: { style: 'thin' }, left: { style: 'thin' }, bottom: { style: 'thin' }, right: { style: 'thin' } };
const RESULT_STYLE = { PASS: ['FFC6EFCE', 'FF006100'], FAIL: ['FFFFC7CE', 'FF9C0006'] };
const VERDICT_BG = { 자동화: 'FFDDEBF7', 수동: 'FFFFF2CC' };

// 셀 서식 일괄 적용
function style(cell, { bold = false, bg, center = false, color } = {}) {
  cell.font = { ...FONT, bold, ...(color ? { color: { argb: color } } : {}) };
  cell.border = BORDER;
  cell.alignment = { vertical: 'middle', horizontal: center ? 'center' : 'left', wrapText: true };
  if (bg) cell.fill = bg;
}
function header(ws, titles) {
  titles.forEach((h, i) => { const c = ws.getRow(1).getCell(i + 1); c.value = h; style(c, { bold: true, bg: GRAY, center: true }); });
}
// TC 전체 결과: 모든 스텝 결과가 있으면 PASS/FAIL, 없으면 미수행
function overall(id) {
  const r = RESULTS[id];
  if (!r || !r.steps || r.steps.length === 0 || r.steps.some((s) => !s)) return '미수행';
  return r.steps.includes('FAIL') ? 'FAIL' : 'PASS';
}

// TC 시트: 테스트 환경 블록 + TC 표 (원본 캡처와 같은 배치)
function addTcSheet(wb, tc) {
  const ws = wb.addWorksheet(tc.id, { views: [{ showGridLines: false }] });
  ws.columns = [14, 13, 9, 26, 42, 50, 9, 24].map((width) => ({ width }));

  ws.mergeCells('A1:C1');
  ws.getCell('A1').value = '테스트 환경';
  style(ws.getCell('A1'), { bold: true, bg: GRAY, center: true });
  ws.mergeCells('B2:C2');
  const env = [['A2', '테스트 기기(OS)', true], ['B2', ENV.device], ['D2', 'OS', true], ['E2', ENV.os], ['F2', '앱 버전', true], ['G2', ENV.app]];
  for (const [addr, v, head] of env) { ws.getCell(addr).value = v; style(ws.getCell(addr), { bold: !!head, bg: head ? GRAY : undefined, center: true }); }

  ['테스트 ID', '테스트 명', '기능영역', '사전 조건', '재현스텝', '기대결과', '결과', '비고'].forEach((h, i) => {
    const c = ws.getRow(4).getCell(i + 1); c.value = h; style(c, { bold: true, bg: GRAY, center: true });
  });
  const stepResults = (RESULTS[tc.id] && RESULTS[tc.id].steps) || [];
  tc.steps.forEach(([step, expected, note], i) => {
    const r = ws.getRow(5 + i);
    const result = stepResults[i] || '';
    [tc.id, tc.name, tc.area, tc.pre, step, expected, result, note].forEach((v, j) => {
      const c = r.getCell(j + 1); c.value = v;
      const rs = RESULT_STYLE[result];
      style(c, { center: j < 3 || j === 6, ...(j === 6 && rs ? { bg: fill(rs[0]), color: rs[1] } : {}) });
    });
    r.height = /\n/.test(step + expected) ? 30 : 18;
  });
  const last = 4 + tc.steps.length;
  for (const col of ['A', 'B', 'C', 'D']) ws.mergeCells(`${col}5:${col}${last}`);
}

// 수행 결과 요약 시트: 수행 방식은 자동화 선정 결과를 따른다
function addSummarySheet(wb) {
  const ws = wb.addWorksheet('수행결과', { views: [{ showGridLines: false }] });
  ws.columns = [14, 16, 10, 12, 9, 9, 40].map((width) => ({ width }));
  header(ws, ['테스트 ID', '테스트 명', '수행 방식', '수행일자', '수행자', '결과', '비고']);
  TCS.forEach((tc, i) => {
    const verdict = verdictOf(tc.id);
    const r = RESULTS[tc.id] || {};
    const result = overall(tc.id);
    const row = [tc.id, tc.name, verdict, r.date || '-', r.tester || '-', result, ''];
    row.forEach((v, j) => {
      const c = ws.getRow(2 + i).getCell(j + 1); c.value = v;
      const rs = RESULT_STYLE[result];
      style(c, {
        center: j < 6,
        ...(j === 2 ? { bg: fill(VERDICT_BG[verdict]), bold: true } : {}),
        ...(j === 5 ? (rs ? { bg: fill(rs[0]), color: rs[1] } : { bg: fill('FFF2F2F2'), color: 'FF666666' }) : {}),
      });
    });
  });
}

// 자동화 선정 결과 시트
function addAutomationSheet(wb) {
  const ws = wb.addWorksheet('자동화선정', { views: [{ showGridLines: false }] });
  ws.columns = [14, 16, 7, 7, 7, 7, 9, 9, 7, 9, 64].map((width) => ({ width }));
  header(ws, ['테스트 ID', '테스트 명', '안전', '안정', '반복', '명확', '수동비용', '유지보수', '점수', '판정', '근거']);
  AUTO.forEach(([id, name, rep, clear, cost, maint, verdict, reason], i) => {
    const stable = rep !== null;
    const row = [id, name, 'O', stable ? 'O' : 'X', rep ?? '-', clear ?? '-', cost ?? '-', maint ?? '-', stable ? rep + clear + cost + maint : '-', verdict, reason];
    row.forEach((v, j) => {
      const c = ws.getRow(2 + i).getCell(j + 1); c.value = v;
      style(c, {
        center: j !== 1 && j !== 10, bold: j === 9,
        ...(j === 9 ? { bg: fill(VERDICT_BG[verdict]) } : {}),
        ...(j === 3 && !stable ? { color: 'FFC00000', bold: true } : {}),
      });
    });
  });
  const n = AUTO.length + 3;
  const auto = AUTO.filter((a) => a[6] === '자동화').length;
  ws.getCell(`A${n}`).value = '판정 기준 : 필수 조건(안전·안정) 통과 후 반복/명확/수동비용/유지보수 각 1~3점 합산 → 10점 이상 자동화 / 7~9점 보류 / 6점 이하 수동';
  ws.getCell(`A${n + 1}`).value = `결과 : 전체 ${AUTO.length}건 중 자동화 ${auto}건, 수동 ${AUTO.length - auto}건 / 결제 기능은 테스트 범위에서 제외`;
  for (const a of [`A${n}`, `A${n + 1}`]) ws.getCell(a).font = FONT;
}

// 발견 이슈 시트: 이슈 1건 = 1행
function addIssueSheet(wb) {
  const ws = wb.addWorksheet('이슈', { views: [{ showGridLines: false }] });
  ws.columns = [7, 26, 16, 11, 16, 7, 34, 28, 40, 40, 40].map((width) => ({ width }));
  header(ws, ['이슈 ID', '제목', '분류', '심각도', '관련 TC', '리스크', '재현 경로', '기대 결과', '실제 결과', '판단 근거', '후속 조치']);
  ISSUES.forEach((it, i) => {
    const row = ws.getRow(2 + i);
    [it.id, it.title, it.type, it.severity, it.tc, it.risk, it.steps, it.expected, it.actual, it.basis, it.followup].forEach((v, j) => {
      const c = row.getCell(j + 1); c.value = v; style(c, { center: j === 0 || j === 3 || j === 5 });
    });
    row.height = 75;
  });
}

(async () => {
  const wb = new ExcelJS.Workbook();
  TCS.forEach((tc) => addTcSheet(wb, tc));
  addSummarySheet(wb);
  addAutomationSheet(wb);
  addIssueSheet(wb);
  const out = path.join(__dirname, '메가커피_주문_테스트케이스.xlsx');
  await wb.xlsx.writeFile(out);
  console.log('저장:', out);
})();
