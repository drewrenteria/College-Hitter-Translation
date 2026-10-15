const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1194/chrome-linux/chrome' });
  const pg = await b.newPage();
  await pg.goto('file:///root/cht2/deck/brief.html', { waitUntil: 'networkidle' });
  await pg.pdf({ path: '/root/cht2/deck/college_hitter_translation_brief.pdf',
                 format: 'Letter', printBackground: true,
                 margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await b.close();
})();
