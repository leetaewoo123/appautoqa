// portfolio.html + tc-data.js → PDF (가로 A4)
// HTML의 <!--TC_PAGES--> / <!--AUTO_TABLE--> / <!--RESULT_TABLE--> / <!--ISSUE_TABLE--> 자리에 데이터로 만든 표를 넣는다
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');
const { ENV, TCS, AUTO, RESULTS, ISSUES, verdictOf } = require('./tc-data');

const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\n/g, '<br>');
const resultCell = (r) => (r === 'PASS' ? '<td class="pass">PASS</td>' : r === 'FAIL' ? '<td class="fail">FAIL</td>' : '<td class="na"></td>');
const verdictCell = (v) => `<td class="${v === '자동화' ? 'auto' : 'manual'}">${v}</td>`;
const overall = (id) => {
  const r = RESULTS[id];
  if (!r || !r.steps || r.steps.length === 0 || r.steps.some((s) => !s)) return '미수행';
  return r.steps.includes('FAIL') ? 'FAIL' : 'PASS';
};

// TC 1건 = 슬라이드 1장 (원본과 같은 배치: 환경 표 + TC 표)
function tcPage(tc, idx) {
  const res = (RESULTS[tc.id] && RESULTS[tc.id].steps) || [];
  const n = tc.steps.length;
  const rows = tc.steps.map(([step, expected, note], i) => {
    const head = i === 0
      ? `<td class="c" rowspan="${n}">${tc.id}</td><td class="c" rowspan="${n}">${esc(tc.name)}</td><td class="c" rowspan="${n}">${tc.area}</td><td rowspan="${n}">${esc(tc.pre)}</td>`
      : '';
    const edge = /^(예외|경계값)/.test(note) ? ' class="edge"' : '';
    return `<tr>${head}<td>${esc(step)}</td><td>${esc(expected)}</td>${resultCell(res[i])}<td${edge}>${esc(note)}</td></tr>`;
  }).join('\n');
  return `<section class="page"><i class="tick l"></i><i class="tick r"></i>
  <div class="body">
    <h1>04<span class="t">테스트 케이스</span></h1>
    <p class="tc-title">4.${idx + 1} ${tc.id} ${esc(tc.title)}</p>
    <table class="env"><tr><th style="width:12%">테스트 기기(OS)</th><td style="width:12%">${ENV.device}</td><th style="width:14%">OS</th><td style="width:20%">${ENV.os}</td><th style="width:22%">앱 버전</th><td>${ENV.app}</td></tr></table>
    <table>
      <tr><th style="width:9%">테스트 ID</th><th style="width:8%">테스트 명</th><th style="width:6%">기능영역</th><th style="width:14%">사전 조건</th><th style="width:23%">재현스텝</th><th style="width:26%">기대결과</th><th style="width:5%">결과</th><th style="width:9%">비고</th></tr>
${rows}
    </table>
  </div>
</section>`;
}

function autoTable() {
  const rows = AUTO.map(([id, name, rep, clear, cost, maint, verdict, reason]) => {
    const stable = rep !== null;
    const cells = stable ? [rep, clear, cost, maint, rep + clear + cost + maint] : ['-', '-', '-', '-', '-'];
    return `<tr><td class="c">${id}</td><td>${esc(name)}</td><td class="c">O</td><td class="c${stable ? '' : ' x'}">${stable ? 'O' : 'X'}</td>${cells.map((v) => `<td class="c">${v}</td>`).join('')}${verdictCell(verdict)}<td>${esc(reason)}</td></tr>`;
  }).join('\n');
  const auto = AUTO.filter((a) => a[6] === '자동화').length;
  return `<table>
      <tr><th style="width:9%">테스트 ID</th><th style="width:12%">테스트 명</th><th style="width:5%">안전</th><th style="width:5%">안정</th><th style="width:5%">반복</th><th style="width:5%">명확</th><th style="width:6%">수동비용</th><th style="width:6%">유지보수</th><th style="width:5%">점수</th><th style="width:7%">판정</th><th>근거</th></tr>
${rows}
    </table>
    <p class="note">결과 : 전체 ${AUTO.length}건 중 자동화 ${auto}건, 수동 ${AUTO.length - auto}건 / 결제 기능은 실제 결제가 발생하므로 테스트 범위에서 제외함</p>`;
}

function resultTable() {
  const rows = TCS.map((tc) => {
    const r = RESULTS[tc.id] || {};
    const o = overall(tc.id);
    const cls = o === 'PASS' ? 'pass' : o === 'FAIL' ? 'fail' : 'na';
    return `<tr><td class="c">${tc.id}</td><td class="c">${esc(tc.name)}</td>${verdictCell(verdictOf(tc.id))}<td class="c">${r.date || '-'}</td><td class="c">${r.tester || '-'}</td><td class="${cls}">${o}</td><td></td></tr>`;
  }).join('\n');
  const done = TCS.filter((t) => overall(t.id) !== '미수행');
  const pass = done.filter((t) => overall(t.id) === 'PASS').length;
  return `<table>
      <tr><th style="width:11%">테스트 ID</th><th style="width:14%">테스트 명</th><th style="width:9%">수행 방식</th><th style="width:11%">수행일자</th><th style="width:7%">수행자</th><th style="width:8%">결과</th><th>비고</th></tr>
${rows}
    </table>
    <p class="note">결과 : 수행 ${done.length}건 / PASS ${pass}건 / FAIL ${done.length - pass}건 (전체 ${TCS.length}건)</p>`;
}

// 이슈 상세: 이슈 1건 = 항목/내용 2열 표
function issueTable() {
  return ISSUES.map((it) => {
    const rows = [
      ['이슈 ID', `${it.id} ${it.title}`], ['분류', it.type], ['심각도', it.severity], ['관련 TC / 리스크', `${it.tc} / ${it.risk}`],
      ['재현 경로', it.steps], ['기대 결과', it.expected], ['실제 결과', it.actual], ['판단 근거', it.basis], ['후속 조치', it.followup],
    ].map(([k, v]) => `<tr><th style="width:16%">${k}</th><td>${esc(v)}</td></tr>`).join('\n');
    return `<table>\n${rows}\n    </table>`;
  }).join('\n');
}

(async () => {
  const src = fs.readFileSync(path.join(__dirname, 'portfolio.html'), 'utf8');
  const html = src
    .replace('<!--TC_PAGES-->', TCS.map(tcPage).join('\n\n'))
    .replace('<!--AUTO_TABLE-->', autoTable())
    .replace('<!--RESULT_TABLE-->', resultTable())
    .replace('<!--ISSUE_TABLE-->', issueTable());
  const built = path.join(__dirname, '.portfolio.built.html');
  fs.writeFileSync(built, html);

  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(pathToFileURL(built).href);
  const out = path.join(__dirname, '이태우_포트폴리오_v2.pdf');
  await page.pdf({ path: out, width: '297mm', height: '210mm', printBackground: true });
  await browser.close();
  console.log('저장:', out);
})();
