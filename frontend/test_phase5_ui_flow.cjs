const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({ headless: "new" });
  const page = await browser.newPage();
  
  // Track console logs to capture my custom App.jsx log
  page.on('console', msg => {
    console.log('BROWSER CONSOLE:', msg.text());
  });
  
  // 1. Open WorkflowX
  await page.goto('http://localhost:5173/', { waitUntil: 'networkidle0' });
  
  // 2. Click Dashboard
  await page.click('a[href="#dashboard"]');
  await new Promise(r => setTimeout(r, 500));
  
  // 3. Click Workflows
  await page.click('a[href="#workflows"]');
  await new Promise(r => setTimeout(r, 500));
  
  // 4. Click View on first workflow
  try {
    const viewButtons = await page.$$('button');
    let viewBtn = null;
    for (const btn of viewButtons) {
        const text = await page.evaluate(el => el.textContent, btn);
        if (text === 'View') { viewBtn = btn; break; }
    }
    if (viewBtn) {
        await viewBtn.click();
        await new Promise(r => setTimeout(r, 1000));
    } else {
        console.log("No View button found in Workflows");
    }
  } catch (err) {
      console.log("Failed clicking view: " + err);
  }
  
  // 5. Click Incidents
  await page.click('a[href="#incidents"]');
  await new Promise(r => setTimeout(r, 1000));
  
  // Verify what's on screen
  const content = await page.content();
  if (content.includes('Run Workflow')) {
      console.log("TEST FAILED: Run Workflow text still visible");
  } else if (content.includes('Incident Detail') || content.includes('data-table')) {
      console.log("TEST PASSED: IncidentsPage is correctly rendered");
  } else if (content.includes('Incidents module coming soon')) {
      console.log("TEST FAILED: Old Incidents module text is visible");
  } else {
      console.log("TEST RESULT UNKNOWN. Content snapshot:");
      console.log(content.substring(0, 500));
  }
  
  await browser.close();
})();
