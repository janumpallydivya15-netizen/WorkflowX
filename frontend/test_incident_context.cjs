const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({ headless: "new" });
  const page = await browser.newPage();
  
  await page.goto('http://localhost:5173/', { waitUntil: 'networkidle0' });
  
  // Click Incidents in sidebar
  await page.click('a[href="#incidents"]');
  await new Promise(r => setTimeout(r, 1000));
  
  // View incident 11
  let content = await page.content();
  if (content.includes('Incident Workflow') && content.includes('Customer Data Pipeline')) {
      console.log("SUCCESS: Incident list uses workflow names instead of IDs.");
  } else {
      console.log("FAILED: Workflow names not found in incident list.");
  }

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
  content = await page.content();
  
  console.log("INCIDENT 11 DETAILS:");
  if (content.includes('Previous Step:</strong> None')) console.log("Prev Step OK: None");
  if (content.includes('Failed Step:</strong> Step 1')) console.log("Failed Step OK: Step 1");
  if (content.includes('Next Step:</strong> Store the data')) console.log("Next Step OK: Store the data");
  if (content.includes('Step Order:</strong> 1')) console.log("Step Order OK: 1");
  if (content.includes('Total Enabled Steps:</strong> 2')) console.log("Total Enabled OK: 2");
  if (content.includes('Completed Steps:</strong> 0')) console.log("Completed OK: 0");

  // Go back
  await page.evaluate(() => {
      const btns = document.querySelectorAll('button');
      for (const b of btns) {
          if (b.innerText.includes('Back to Incidents')) {
              b.click();
              return;
          }
      }
  });
  await new Promise(r => setTimeout(r, 1000));

  // Click View on Incident 2
  await page.evaluate(() => {
      const rows = document.querySelectorAll('.data-table tbody tr');
      for (const row of rows) {
          if (row.cells[0].innerText === '2') {
              row.querySelector('button').click();
              return;
          }
      }
  });

  await new Promise(r => setTimeout(r, 1000));
  content = await page.content();
  
  console.log("\nINCIDENT 2 DETAILS:");
  if (content.includes('Previous Step:</strong> Extract Customer Data')) console.log("Prev Step OK: Extract");
  if (content.includes('Failed Step:</strong> Validate Customer Records')) console.log("Failed Step OK: Validate");
  if (content.includes('Next Step:</strong> Store Customer Data')) console.log("Next Step OK: Store");
  if (content.includes('Step Order:</strong> 2')) console.log("Step Order OK: 2");
  if (content.includes('Total Enabled Steps:</strong> 3')) console.log("Total Enabled OK: 3");
  if (content.includes('Completed Steps:</strong> 1')) console.log("Completed OK: 1");

  await browser.close();
})();
