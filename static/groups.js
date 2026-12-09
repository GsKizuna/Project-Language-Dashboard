window.projectGroups = [];
const groupOpen = new Map();
window.renderProjectGroups = (projects, renderCard) => {
  const groups = window.projectGroups || [];
  if (!groups.length) return projects.map(renderCard).join('');
  document.querySelectorAll('[data-group-key]').forEach(d => groupOpen.set(d.dataset.groupKey,d.open));
  const buckets = new Map(groups.map(g => [g.id, []]));
  const unassigned = [];
  for (const p of projects) {
    const matches = groups.filter(g => g.paths.includes(p.path) || (g.prefixes || (g.prefix ? [g.prefix] : [])).some(prefix => prefix && p.name.toLowerCase().startsWith(prefix.toLowerCase())));
    if (matches.length) for (const g of matches) buckets.get(g.id).push(p);
    else unassigned.push(p);
  }
  const labels = {fr:'Projets non classés',en:'Unclassified projects',de:'Nicht zugeordnete Projekte',es:'Proyectos sin clasificar'};
  const section = (key,name,color,items) => {
    if (!items.length) return '';
    const bytes = items.reduce((s,p)=>s+p.total_bytes,0);
    const files = items.reduce((s,p)=>s+p.source_files,0);
    const totals = new Map();
    for (const p of items) for (const l of p.languages || []) totals.set(l.name,(totals.get(l.name)||0)+Number(l.bytes||0));
    const total = [...totals.values()].reduce((a,b)=>a+b,0);
    const distribution = [...totals].sort((a,b)=>b[1]-a[1]).map(([name,bytes])=>`<span class="chip">${escapeHtml(name)} ${total ? (100*bytes/total).toFixed(1) : 0}%</span>`).join(" ");
    return `<details data-group-key="${key}" ${groupOpen.get(String(key))===false?'':'open'} class="project-group" style="--group-color:${/^#[0-9a-f]{6}$/i.test(color) ? color : '#6f42c1'}"><summary style="cursor:pointer;font-weight:bold;padding:10px">${escapeHtml(name)} · ${items.length} · ${files.toLocaleString(currentLocale)} ${escapeHtml(t('files'))} · ${formatBytes(bytes)}</summary><div class="group-distribution">${distribution}</div><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:14px">${items.map(renderCard).join('')}</div></details>`;
  };
  return groups.filter(g=>!g.hidden).map(g=>section(g.id,g.name,g.color,buckets.get(g.id))).join('')+section('unassigned',labels[currentLocale]||labels.en,'#6f42c1',unassigned);
};
