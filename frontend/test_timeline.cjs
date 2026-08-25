const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  
  await page.goto('http://localhost:5173');
  
  // Click Incidents tab
  const links = await page.$$('a');
  for (const link of links) {
     const text = await page.evaluate(el => el.textContent, link);
     if (text === 'Incidents') {
         await link.click();
         break;
     }
  }

  await new Promise(r => setTimeout(r, 2000));
  
  // Click View on the first incident (which is 38)
  const buttons = await page.$$('button');
  for (const btn of buttons) {
      const text = await page.evaluate(el => el.textContent, btn);
      if (text === 'View') {
          await btn.click();
          break;
      }
  }
  
  await new Promise(r => setTimeout(r, 2000));
  
  const content = await page.evaluate(() => {
      const h3s = document.querySelectorAll('h3');
      for (const h3 of h3s) {
          if (h3.innerText.includes('Incident Timeline')) {
              // The timeline container is the next sibling
              const container = h3.nextElementSibling;
              return container.innerText;
          }
      }
      return "Timeline not found.";
  });
  console.log("TIMELINE_CONTENT: " + content.substring(0, 1000));

  await browser.close();
})();
