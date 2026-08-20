const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({ headless: "new" });
  const page = await browser.newPage();
  
  // Track console errors
  page.on('console', msg => {
    if (msg.type() === 'error') console.log('BROWSER ERROR:', msg.text());
  });
  
  await page.goto('http://localhost:5173/incidents', { waitUntil: 'networkidle0' });
  
  // Wait for incidents table to render
  try {
    await page.waitForSelector('.data-table', { timeout: 3000 });
    console.log("Incidents table rendered.");
    
    // Check if the incident data is present
    const content = await page.content();
    if (content.includes('API_FAILURE') || content.includes('TIMEOUT')) {
      console.log("Incident data correctly populated.");
    } else {
      console.log("Incidents table exists but expected Phase 4 failed execution data might be missing.");
    }
  } catch (err) {
    const content = await page.content();
    if (content.includes('No incidents found.')) {
      console.log("Incidents loaded successfully, but no incidents in DB.");
    } else {
      console.log("Failed to load incidents UI properly: " + err);
    }
  }
  
  await browser.close();
})();
