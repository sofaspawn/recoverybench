"use strict";
const $ = id => document.getElementById(id);
const languages = {python:"Python", rust:"Rust", cpp:"C++20", go:"Go", typescript:"TypeScript"};
const outcomes = {
  pass:["Passed","#a0fa99"], hidden:["Private failure","#8ab7ff"],
  visible:["Public failure","#f3bc6e"], unchanged:["Unchanged","#aa94da"],
  execution:["Did not run","#e98679"]
};
const html = text => String(text).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
const label = item => languages[item.lang]+" / "+item.name;
const pct = ratio => Number((100*ratio).toFixed(1))+"%";
function cells(rows) {
  const groups = new Map();
  for (const row of rows) {
    if (!groups.has(row[0])) groups.set(row[0], []);
    groups.get(row[0]).push(row);
  }
  return groups;
}

function score(model) {
  const rows = model.rows.filter(([task]) =>
    (!$("issue").value || task.startsWith($("issue").value+"-")) &&
    (!$("arm").value || task.endsWith("-"+$("arm").value)));
  const counts = {};
  for (const row of rows) counts[row[3]] = (counts[row[3]] || 0) + 1;
  const wins = counts.pass || 0;
  const groups = [...cells(rows).values()];
  const solved = groups.filter(group => group.some(r => r[3] === "pass")).length;
  return {name:model.name, rows, counts, wins, one:wins/rows.length, five:solved/groups.length};
}
