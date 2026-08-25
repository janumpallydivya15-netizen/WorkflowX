const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  
  await page.goto('http://localhost:5173');
  
  await new Promise(r => setTimeout(r, 2000));
  
  // Click Notifications link in sidebar
  await page.evaluate(() => {
    const links = Array.from(document.querySelectorAll('.nav-links a'));
    const notifLink = links.find(a => a.innerText.includes('Notifications'));
    if (notifLink) notifLink.click();
  });
  
  await new Promise(r => setTimeout(r, 2000));
  
  const content = await page.evaluate(() => document.body.innerText);
  console.log(content.substring(0, 1500));

  await browser.close();
})();
