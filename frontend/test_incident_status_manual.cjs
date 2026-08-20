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
  
  let content = await page.content();
  console.log("Current status: ", content.match(/<div><strong>Status:<\/strong> (.*?)<\/div>/)[1]);

  await browser.close();
})();
