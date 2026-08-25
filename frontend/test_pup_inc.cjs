const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  
  page.on('response', response => {
    if (response.url().includes('/api/')) {
       console.log(`${response.request().method()} ${response.url()} ${response.status()}`);
    }
  });
  
  page.on('console', msg => console.log('PAGE LOG:', msg.text()));

  await page.goto('http://localhost:5173');
  
  // click nav link for incidents
  const links = await page.$$('button');
  for (const link of links) {
     const text = await page.evaluate(el => el.textContent, link);
     if (text === 'Incidents') {
         console.log("Clicking Incidents");
         await link.click();
         break;
     }
  }

  await new Promise(r => setTimeout(r, 2000));
  
  const html = await page.evaluate(() => document.body.innerText);
  console.log(html.substring(0, 1000));

  await browser.close();
})();
