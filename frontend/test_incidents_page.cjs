const puppeteer = require('puppeteer');
(async () => {
    const browser = await puppeteer.launch();
    const page = await browser.newPage();
    
    // Catch console errors
    page.on('console', msg => console.log('PAGE LOG:', msg.text()));
    
    await page.goto('http://localhost:5173', { waitUntil: 'networkidle0' });
    
    // Click on Incidents tab
    const tabs = await page.$$('.nav-link, button');
    for (let tab of tabs) {
        const text = await page.evaluate(el => el.textContent, tab);
        if (text.includes('Incidents')) {
            await tab.click();
            break;
        }
    }
    
    await new Promise(r => setTimeout(r, 2000));
    
    const content = await page.evaluate(() => {
        const h2 = document.querySelector('h2');
        if (h2 && h2.innerText.includes('Incidents')) {
            const table = document.querySelector('.data-table');
            if (table) return "TABLE: " + table.innerText;
            return "BODY: " + document.body.innerText;
        }
        return "Not on incidents page. Body: " + document.body.innerText;
    });
    console.log(content.substring(0, 1000));
    await browser.close();
})();
