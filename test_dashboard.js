// Optional offline smoke test of the generated report's actual region-filter logic.
// Run after python report.py: node test_dashboard.js
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const path = require("node:path");
const html = fs.readFileSync(path.join(__dirname,"Retail_Report.html"),"utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
let change;
const elements = {
  region: {value:"All regions", addEventListener:(event, fn)=>{assert.equal(event,"change");change=fn;}},
  revenue:{},count:{},average:{},category:{},trend:{}
};
vm.runInNewContext(script,{document:{getElementById:id=>elements[id]},Intl});
const checks = {
 "All regions":[35400,48,737.5],"North":[11320,16,707.5],
 "South":[11800,16,737.5],"West":[12280,16,767.5]
};
const money=new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2});
let oldCategory, oldTrend;
for(const [region,[revenue,count,average]] of Object.entries(checks)){
 elements.region.value=region;change();
 assert.equal(elements.revenue.textContent,money.format(revenue));
 assert.equal(elements.count.textContent,count);
 assert.equal(elements.average.textContent,money.format(average));
 for(const key of ["category","trend"]) assert.ok(elements[key].src.startsWith("data:image/png;base64,"));
 if(oldCategory) assert.notEqual(elements.category.src,oldCategory);
 if(oldTrend) assert.notEqual(elements.trend.src,oldTrend);
 oldCategory=elements.category.src;oldTrend=elements.trend.src;
 console.log("PASS: "+region+" — all three cards and both chart images update.");
}
