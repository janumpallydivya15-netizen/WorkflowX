const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({ headless: "new" });
  const page = await browser.newPage();
  
  await page.goto('http://localhost:5173/', { waitUntil: 'networkidle0' });
  
  await page.click('a[href="#incidents"]');
  await new Promise(r => setTimeout(r, 1000));
  
  // Click View on Incident 11
  await page.evaluate(() => {
      const rows = document.querySelectorAll('.data-table tbody tr');
      for (const row of rows) {
          if (row.cells[0].innerText === '11') {
              row.querySelector('button').click();
              return;
          }
      }
  });
  
  await new Promise(r => setTimeout(r, 1000));
  
  // Update status to ANALYZING
  await page.evaluate(() => {
      const btns = document.querySelectorAll('button');
      for (const b of btns) {
          if (b.innerText === 'Set ANALYZING') {
              b.click();
              return;
          }
      }
  });

  await new Promise(r => setTimeout(r, 1000));
  const content = await page.content();
  
  if (content.includes('<div><strong>Status:</strong> ANALYZING</div>')) {
      console.log("STATUS UPDATE SUCCESS: Status changed to ANALYZING");
  } else {
      console.log("STATUS UPDATE FAILED");
  }

  // Restore status to OPEN
  await page.evaluate(() => {
      const btns = document.querySelectorAll('button');
      for (const b of btns) {
          if (b.innerText === 'Set OPEN') {
              b.click();
              return;
          }
      }
  });
  await new Promise(r => setTimeout(r, 1000));

  await browser.close();
})();
