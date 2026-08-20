const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  
  page.on('response', response => {
    console.log(`${response.request().method()} ${response.url()} ${response.status()}`);
  });
  
  page.on('console', msg => console.log('PAGE LOG:', msg.text()));

  await page.goto('http://localhost:5173/');
  
  // Wait a bit
  await new Promise(r => setTimeout(r, 1000));
  
  // Click on "Workflows" link
  const workflowsLink = await page.$('a[href="#workflows"]');
  if (workflowsLink) {
    await workflowsLink.click();
  } else {
    console.log('Workflows link not found');
  }
  
  // Wait for the workflow list to load
  await page.waitForSelector('table.data-table button', { timeout: 5000 }).catch(e => console.log('Table not found'));
  
  // Find the 'View' button and click it
  const viewButtons = await page.$$('table.data-table button');
  let clicked = false;
  for (const btn of viewButtons) {
    const text = await page.evaluate(el => el.textContent, btn);
    if (text === 'View') {
      await btn.click();
      clicked = true;
      break;
    }
  }
  
  if (!clicked) {
    console.log('View button not found');
  } else {
    // Wait a bit for requests to fire
    await new Promise(r => setTimeout(r, 2000));
  }
  
  await browser.close();
})();
