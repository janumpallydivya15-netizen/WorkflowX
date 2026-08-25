const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  
  await page.goto('http://localhost:5173/#notifications');
  
  // Wait a bit for React to render and API requests to finish
  await new Promise(r => setTimeout(r, 2000));
  
  const content = await page.evaluate(() => document.body.innerText);
  console.log(content.substring(0, 1500));

  await browser.close();
})();
