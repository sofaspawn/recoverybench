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

let sort = "one", direction = -1, selected = null;
function bar(counts) {
  const parts = Object.entries(outcomes).filter(([key]) => counts[key]);
  const title = parts.map(([k,[name]]) => name+" "+counts[k]).join(", ");
  return `<div class="bar" role="img" aria-label="${title}" title="${title}">` +
    parts.map(([k,[,color]]) => `<span style="--color:${color};flex:${counts[k]}"></span>`).join("")+"</div>";
}

function ranking() {
  const data = study.models.map(score).sort((a,b) => direction *
    (sort==="name" ? a.name.localeCompare(b.name) : a[sort]-b[sort]));
  const issues = $("issue").value ? 1 : 5;
  $("scope").textContent = `${data.length} models · ${issues} pilot issue${issues===1?"":"s"} · ${data.length*data[0].rows.length} edits · Faulty line supplied`;
  document.querySelectorAll("[data-sort]").forEach(btn => {
    const active = btn.dataset.sort === sort;
    btn.parentElement.removeAttribute("aria-sort");
    if (active) btn.parentElement.setAttribute("aria-sort", direction===1?"ascending":"descending");
    btn.textContent = btn.textContent.split(" ")[0]+(active ? direction===1?" ↑":" ↓":"");
  });
  let rank = 1;
  $("ranks").innerHTML = data.map((m,i) => {
    if (i && m.one!==data[i-1].one) rank=i+1;
    const active = selected===m.name;
    return `<tr class="${active?"chosen":""}"><td>${sort==="one" && direction<0?rank:"·"}</td>
      <td><button aria-expanded="${active}" aria-controls="detail">${html(m.name)}</button></td>
      <td class="${m.wins?"win":""}">${pct(m.one)}</td><td>${pct(m.five)}</td>
      <td class="counts">${m.wins}/${m.rows.length}</td><td class="distribution">${bar(m.counts)}</td>
      <td aria-hidden="true">${active?"−":"+"}</td></tr>`;
  }).join("");
