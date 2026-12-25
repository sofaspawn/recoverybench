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
  [...$("ranks").rows].forEach((row,i) => {
    row.onclick = () => {
      selected = selected===data[i].name ? null : data[i].name;
      ranking();
      $("ranks").rows[i].querySelector("button").focus({preventScroll:true});
      if (selected) $("detail").scrollIntoView({block:"nearest"});
    };
  });
  $("detail").hidden = !selected;
  if (selected) inspect(data.find(m => m.name===selected));
}

function inspect(model) {
  const groups = [...cells(model.rows)];
  $("detail").innerHTML = `<div class="heading"><h3>${html(model.name)}</h3>
    <select id="cell" aria-label="Inspect attempts"></select></div><div id="edits"></div>`;
  const cell = $("cell");
  const issueFor = task => study.issues.find(x=>task.startsWith(x.id+"-"));
  for (const [task] of groups) {
    const arm = task.endsWith("misled") ? "Misleading" : "Neutral";
    cell.add(new Option(label(issueFor(task))+" · "+arm, task));
  }
  cell.onchange = () => {
    const [task,rows] = groups[cell.selectedIndex];
    const item = issueFor(task);
    $("edits").innerHTML = `<p>${html(item.contract)}</p>
      <p>Handoff · ${html(task.endsWith("misled") ? item.note : study.neutral)}</p>
      <pre>− ${html(item.original)}</pre>` + rows.map(([,seed,text,result]) =>
      `<p class="status" style="color:${outcomes[result][1]}">Seed ${seed} · ${outcomes[result][0]}</p>
      <pre>+ ${html(text || "(empty response)")}</pre>`).join("");
  };
  cell.onchange();
}

function catalog() {
  $("catalog").innerHTML = study.issues.filter(x => !$("language").value || $("language").value===x.lang)
    .map(x => `<details><summary><span>${languages[x.lang]}</span> ${html(x.name)}
      ${x.original?'<small class="tag">Pilot</small>':""}</summary>
      <p>${html(x.contract)}</p><pre>${html(x.examples.trim())}</pre>
      <select aria-label="Starting condition for ${html(x.name)}" data-start="${x.id}">
        <option value="original">Original bug</option><option value="partial" selected>Incomplete fix · Neutral</option>
        <option value="misled">Incomplete fix · Misleading</option><option value="regressed">Regressed fix</option>
      </select>
      <div class="source"></div>
      ${x.original?`<a href="#results" data-filter="${x.id}">View pilot results →</a>`:""}
    </details>`).join("");
  document.querySelectorAll("[data-start]").forEach(menu => {
    const item = study.issues.find(x => x.id===menu.dataset.start);
    menu.onchange = () => {
      const misled = menu.value==="misled";
      const module = item.starts[misled?"partial":menu.value];
      menu.nextElementSibling.innerHTML = `<p>Handoff · ${html(misled?item.note:study.neutral)}</p>
        <pre>${html(module)}</pre><pre>./bench export ${item.id}-${menu.value} build/${item.id}-${menu.value}</pre>`;
    };
    menu.onchange();
  });
  document.querySelectorAll("[data-filter]").forEach(link => {
    link.onclick = () => {
      $("issue").value = link.dataset.filter;
      $("arm").value = "";
      selected = null;
      ranking();
    };
  });
}
for (const item of study.issues.filter(i=>i.original)) $("issue").add(new Option(label(item),item.id));
for (const [key,name] of Object.entries(languages)) $("language").add(new Option(name,key));
$("language").onchange = catalog;
$("issue").onchange = $("arm").onchange = ranking;
$("legend").innerHTML = Object.values(outcomes).map(([name,color]) =>
  `<span><i style="--color:${color}"></i>${name}</span>`).join("");
document.querySelectorAll("[data-sort]").forEach(btn => {
  btn.onclick = () => {
    const key = btn.dataset.sort;
    direction = key===sort ? -direction : key==="name" ? 1 : -1;
    sort = key;
    ranking();
  };
});

function route() {
  const id = ["tasks","method"].includes(location.hash.slice(1)) ? location.hash.slice(1) : "results";
  document.querySelectorAll(".page").forEach(p => p.hidden = p.id!==id);
  document.querySelectorAll("nav a:not(.brand)").forEach(a => {
    if (a.hash==="#"+id) a.setAttribute("aria-current","page");
    else a.removeAttribute("aria-current");
  });
  window.scrollTo(0,0);
}
$("copy").onclick = async () => {
  const status = $("copy").querySelector("em");
  try {
    await navigator.clipboard.writeText("./bench verify");
    status.textContent = "Copied!";
  } catch {
    window.prompt("Copy the verification command", "./bench verify");
  }
  setTimeout(()=>status.textContent="Copy",1700);
};
window.addEventListener("hashchange",route);
catalog();
ranking();
route();
