const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const context = {window:{},document:{querySelectorAll:()=>[]},escapeHtml:String,currentLocale:'en',t:k=>k,formatBytes:String};
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(__dirname,'../static/groups.js'),'utf8'),context);
context.window.projectGroups = [
{id:1,name:'Ender',color:'#6f42c1',paths:['/a'],prefixes:['Ender-']},
{id:2,name:'CSharp',color:'#008855',paths:['/a'],prefixes:['Ender-']},
{id:3,name:'Hidden',color:'#ffffff',paths:['/b'],prefixes:[],hidden:true}
];
const projects = [{path:'/a',name:'Ender-Core'},{path:'/b',name:'Hidden'},{path:'/c',name:'Other'}].map(p=>({...p,total_bytes:10,source_files:1,languages:[]}));
const html = context.window.renderProjectGroups(projects,p=>`<article>${p.name}</article>`);
assert.equal(html.match(/<article>Ender-Core<\/article>/g).length,2);
assert.equal(html.match(/<article>Other<\/article>/g).length,1);
assert.ok(!html.includes('<article>Hidden</article>'));
assert.ok(html.includes('--group-color:#008855'));
assert.ok(html.includes('Unclassified projects'));
console.log('Multi-group rendering tests passed');
