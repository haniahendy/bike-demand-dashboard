"""Build the self-contained dashboard page: plotly.js, data and code all inlined."""
import csv
import json
import os

from plotly.offline import get_plotlyjs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "dashboard")
FIELDS = ["date", "year", "month", "hour", "season", "holiday", "weekday",
          "workingday", "weather", "temp_c", "humidity_pct", "wind_kph",
          "casual", "registered", "total"]


def load():
    rows = []
    with open(os.path.join(DATA, "hourly.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append({k: (int(r[k]) if k in ("year", "month", "hour", "holiday", "workingday",
                                                "casual", "registered", "total")
                             else float(r[k]) if k in ("temp_c", "humidity_pct", "wind_kph")
                             else r[k]) for k in FIELDS})
    return rows


def main():
    rows = load()
    summary = json.load(open(os.path.join(DATA, "summary.json")))
    payload = {"rows": rows, "summary": summary,
               "seasons": ["winter", "spring", "summer", "autumn"],
               "weathers": ["clear", "mist or cloud", "light rain or snow", "heavy rain or snow"],
               "weekdays": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
               "years": [2011, 2012]}
    html = (TEMPLATE.replace("__PLOTLY__", get_plotlyjs())
                    .replace("__DATA__", json.dumps(payload, separators=(",", ":")))
                    .replace("__TOTAL__", f"{summary['total_rides']:,}")
                    .replace("__ROWS__", f"{summary['rows']:,}")
                    .replace("__FIRST__", summary["first_date"])
                    .replace("__LAST__", summary["last_date"]))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "index.html")
    open(path, "w").write(html)
    print(f"wrote {path} ({os.path.getsize(path)/1e6:.1f} MB), {len(rows)} hourly rows")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capital Bikeshare demand, hour by hour, 2011-2012</title>
<style>
  :root { --ink:#1f2933; --muted:#5f6b7a; --line:#dfe3e8; --accent:#1f6f8b; --bg:#fbfbfa; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink);
         font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
  .wrap { max-width:1180px; margin:0 auto; padding:28px 20px 60px; }
  header h1 { font-size:26px; line-height:1.25; margin:0 0 6px; letter-spacing:-0.01em; }
  header p { color:var(--muted); margin:0 0 4px; font-size:14px; max-width:840px; }
  .src { color:var(--muted); font-size:12.5px; }
  .kpis { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:22px 0 8px; }
  .card { background:#fff; border:1px solid var(--line); border-radius:8px; padding:12px 14px; }
  .card .v { font-size:23px; font-weight:600; letter-spacing:-0.02em; }
  .card .l { font-size:12px; color:var(--muted); margin-top:3px; line-height:1.35; }
  .controls { display:flex; flex-wrap:wrap; gap:14px; align-items:flex-end; background:#fff;
              border:1px solid var(--line); border-radius:8px; padding:12px 14px; margin:16px 0; }
  .ctl { display:flex; flex-direction:column; gap:4px; }
  .ctl label { font-size:11.5px; text-transform:uppercase; letter-spacing:0.06em; color:var(--muted); }
  select { font:inherit; font-size:13.5px; padding:6px 8px; border:1px solid var(--line);
           border-radius:6px; background:#fff; color:var(--ink); min-width:150px; }
  .panel { background:#fff; border:1px solid var(--line); border-radius:8px; padding:8px 10px 2px; margin-bottom:14px; }
  .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
  .panel h2 { font-size:13.5px; margin:8px 4px 2px; font-weight:600; }
  .panel .note { font-size:12px; color:var(--muted); margin:0 4px 6px; }
  .plot { width:100%; }
  footer { margin-top:18px; font-size:12.5px; color:var(--muted); line-height:1.55; }
  @media (max-width:860px) { .kpis { grid-template-columns:1fr 1fr; } .grid2 { grid-template-columns:1fr; } }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>What the Capital Bikeshare clock looks like, and what the weather does to it</h1>
    <p>Every hour of the Washington DC bike-share system for two years, 2011 and 2012: __TOTAL__ rides over
       __ROWS__ hourly records. Pick a year, a season, a weather condition and a day type; every chart follows.</p>
    <div class="src">Source: UCI Machine Learning Repository, Bike Sharing Dataset (Fanaee-T and Gama, 2013),
       CC BY 4.0. Ride counts come from the Capital Bikeshare system data; the weather columns were added by
       the dataset authors. __FIRST__ to __LAST__.</div>
  </header>

  <div class="kpis">
    <div class="card"><div class="v" id="kpi-rides">-</div><div class="l" id="kpi-rides-l">Rides in this view</div></div>
    <div class="card"><div class="v" id="kpi-mean">-</div><div class="l" id="kpi-mean-l">Mean rides per hour</div></div>
    <div class="card"><div class="v" id="kpi-peak">-</div><div class="l" id="kpi-peak-l">Busiest hour</div></div>
    <div class="card"><div class="v" id="kpi-reg">-</div><div class="l" id="kpi-reg-l">Share of rides on annual memberships</div></div>
  </div>

  <div class="controls">
    <div class="ctl"><label for="year">Year</label><select id="year"></select></div>
    <div class="ctl"><label for="season">Season</label><select id="season"></select></div>
    <div class="ctl"><label for="weather">Weather</label><select id="weather"></select></div>
    <div class="ctl"><label for="daytype">Day type</label><select id="daytype"></select></div>
    <div class="ctl"><label for="metric">Riders</label><select id="metric"></select></div>
  </div>

  <div class="panel">
    <h2>Mean rides by hour and weekday</h2>
    <div class="note">Each cell is the average across every matching hour in the two years. The commute ridge sits at 8am and 5pm on weekdays and disappears at the weekend.</div>
    <div id="heat" class="plot" style="height:330px"></div>
  </div>

  <div class="grid2">
    <div class="panel">
      <h2>The shape of the day</h2>
      <div class="note">Mean rides per hour, split by rider type.</div>
      <div id="profile" class="plot" style="height:330px"></div>
    </div>
    <div class="panel">
      <h2>What weather costs</h2>
      <div class="note">Mean rides per hour by reported condition, in this view.</div>
      <div id="weatherplot" class="plot" style="height:330px"></div>
    </div>
  </div>

  <div class="grid2">
    <div class="panel">
      <h2>Temperature against demand</h2>
      <div class="note">One point per hour in the view; the line is the mean in 2 degree bins.</div>
      <div id="temp" class="plot" style="height:330px"></div>
    </div>
    <div class="panel">
      <h2>Month by month, both years</h2>
      <div class="note">Mean rides per hour each month; the gap between the lines is growth, the wave is season.</div>
      <div id="months" class="plot" style="height:330px"></div>
    </div>
  </div>

  <footer>
    Built from the UCI Bike Sharing Dataset (CC BY 4.0), which the authors assembled from Capital Bikeshare
    system data and freemeteo weather records. The weather categories are the dataset's own four levels; only
    three hours in the whole file report heavy rain or snow, so that bar is thin. See the repository README for
    the method, the exact numbers and the limits.
  </footer>
</div>
<script>__PLOTLY__</script>
<script>
const DATA = __DATA__;
const ROWS = DATA.rows;
const FONT = {family:'-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif', size:12, color:'#1f2933'};
const BASE = {font:FONT, margin:{l:56,r:16,t:8,b:40}, paper_bgcolor:'#fff', plot_bgcolor:'#fff',
              hoverlabel:{bgcolor:'#fff', bordercolor:'#dfe3e8', font:FONT}};
const CONFIG = {displayModeBar:false, responsive:true};
const el = id => document.getElementById(id);
const ACCENT = '#1f6f8b', WARM = '#a4452f', MID = '#7fa9ba';

function state() {
  return {year: el('year').value, season: el('season').value, weather: el('weather').value,
          daytype: el('daytype').value, metric: el('metric').value};
}
function view() {
  const s = state();
  return ROWS.filter(r => (s.year === 'all' || r.year === Number(s.year))
    && (s.season === 'all' || r.season === s.season)
    && (s.weather === 'all' || r.weather === s.weather)
    && (s.daytype === 'all' || (s.daytype === 'working' ? r.workingday === 1 : r.workingday === 0)));
}
function mean(a) { return a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0; }
function fmt(n) { return n.toLocaleString('en-US'); }

function kpis() {
  const s = state(), rows = view();
  const totals = rows.map(r => r[s.metric]);
  el('kpi-rides').textContent = fmt(totals.reduce((a, b) => a + b, 0));
  el('kpi-rides-l').textContent = 'Rides in this view (' + rows.length + ' hours)';
  el('kpi-mean').textContent = mean(totals).toFixed(1);
  el('kpi-mean-l').textContent = 'Mean rides per hour';
  const byHour = {};
  rows.forEach(r => { (byHour[r.hour] = byHour[r.hour] || []).push(r[s.metric]); });
  let best = null;
  Object.keys(byHour).forEach(h => {
    const m = mean(byHour[h]);
    if (!best || m > best[1]) best = [h, m];
  });
  el('kpi-peak').textContent = best ? best[0] + ':00' : '-';
  el('kpi-peak-l').textContent = best ? 'Mean ' + best[1].toFixed(1) + ' rides that hour' : '';
  const reg = rows.reduce((a, r) => a + r.registered, 0);
  const cas = rows.reduce((a, r) => a + r.casual, 0);
  el('kpi-reg').textContent = reg + cas ? (100 * reg / (reg + cas)).toFixed(1) + '%' : '-';
  el('kpi-reg-l').textContent = 'Registered riders, casual the rest';
}

function heat() {
  const s = state(), rows = view();
  const days = DATA.weekdays, hours = [...Array(24).keys()];
  const z = days.map(d => hours.map(h => {
    const vals = rows.filter(r => r.weekday === d && r.hour === h).map(r => r[s.metric]);
    return vals.length ? mean(vals) : null;
  }));
  Plotly.react('heat', [{type:'heatmap', z:z, x:hours, y:days, colorscale:[[0,'#f4f6f7'],[0.5,'#7fa9ba'],[1,'#12475a']],
    hovertemplate:'%{y} %{x}:00<br>%{z:.1f} rides<extra></extra>', colorbar:{title:{text:'mean',side:'right'},thickness:10,len:0.8}}],
    Object.assign({}, BASE, {margin:{l:44,r:8,t:8,b:36},
      xaxis:{title:{text:'hour of day',font:{size:11}}, dtick:3},
      yaxis:{autorange:'reversed', tickfont:{size:11}}}), CONFIG);
}

function profile() {
  const s = state(), rows = view();
  const hours = [...Array(24).keys()];
  const reg = hours.map(h => mean(rows.filter(r => r.hour === h).map(r => r.registered)));
  const cas = hours.map(h => mean(rows.filter(r => r.hour === h).map(r => r.casual)));
  Plotly.react('profile', [
    {type:'scatter', mode:'lines', name:'registered', x:hours, y:reg, line:{color:ACCENT,width:2}},
    {type:'scatter', mode:'lines', name:'casual', x:hours, y:cas, line:{color:WARM,width:2}}
  ], Object.assign({}, BASE, {margin:{l:48,r:10,t:8,b:36},
    xaxis:{title:{text:'hour of day',font:{size:11}}, dtick:3}, yaxis:{title:{text:'mean rides per hour',font:{size:11}}, gridcolor:'#eceff1'},
    legend:{orientation:'h', y:-0.22, font:{size:11}}}), CONFIG);
}

function weather() {
  const s = state(), rows = view();
  const cats = DATA.weathers;
  const vals = cats.map(w => mean(rows.filter(r => r.weather === w).map(r => r[s.metric])));
  const counts = cats.map(w => rows.filter(r => r.weather === w).length);
  Plotly.react('weatherplot', [{type:'bar', x:cats, y:vals, marker:{color:[ACCENT,MID,'#c08a2e',WARM]},
    customdata:counts, hovertemplate:'%{x}<br>%{y:.1f} mean rides<br>%{customdata} hours<extra></extra>'}],
    Object.assign({}, BASE, {margin:{l:48,r:10,t:8,b:64},
      xaxis:{tickfont:{size:10.5}}, yaxis:{title:{text:'mean rides per hour',font:{size:11}}, gridcolor:'#eceff1'}}), CONFIG);
}

function tempPlot() {
  const s = state(), rows = view();
  const xs = rows.map(r => r.temp_c), ys = rows.map(r => r[s.metric]);
  const bins = {}, keys = [];
  xs.forEach((x, i) => { const b = Math.round(x / 2) * 2; (bins[b] = bins[b] || []).push(ys[i]); });
  Object.keys(bins).map(Number).sort((a,b)=>a-b).forEach(b => keys.push([b, mean(bins[b])]));
  Plotly.react('temp', [
    {type:'scattergl', mode:'markers', x:xs, y:ys, marker:{size:3, color:'rgba(31,111,139,0.28)'},
     hoverinfo:'skip', showlegend:false},
    {type:'scatter', mode:'lines+markers', x:keys.map(k=>k[0]), y:keys.map(k=>k[1]),
     line:{color:WARM,width:2}, marker:{size:4}, name:'bin mean', hoverinfo:'skip'}
  ], Object.assign({}, BASE, {margin:{l:48,r:10,t:8,b:36},
    xaxis:{title:{text:'temperature (C)',font:{size:11}}, gridcolor:'#eceff1'},
    yaxis:{title:{text:'rides that hour',font:{size:11}}, gridcolor:'#eceff1'}, showlegend:false}), CONFIG);
}

function months() {
  const s = state(), rows = view();
  const traces = DATA.years.map((y, i) => {
    const ys = [...Array(12).keys()].map(m => {
      const vals = rows.filter(r => r.year === y && r.month === m + 1).map(r => r[s.metric]);
      return vals.length ? mean(vals) : null;
    });
    return {type:'scatter', mode:'lines+markers', name:String(y), x:[...Array(12).keys()].map(m=>m+1), y:ys,
            line:{color:i ? ACCENT : MID, width:2}, marker:{size:5}};
  });
  Plotly.react('months', traces, Object.assign({}, BASE, {margin:{l:48,r:10,t:8,b:36},
    xaxis:{title:{text:'month',font:{size:11}}, dtick:1}, yaxis:{title:{text:'mean rides per hour',font:{size:11}}, gridcolor:'#eceff1'},
    legend:{orientation:'h', y:-0.22, font:{size:11}}}), CONFIG);
}

function render() { kpis(); heat(); profile(); weather(); tempPlot(); months(); }

function init() {
  const add = (id, values, labelAll) => {
    const sel = el(id);
    if (labelAll) { const o = document.createElement('option'); o.value='all'; o.textContent=labelAll; sel.appendChild(o); }
    values.forEach(v => { const o = document.createElement('option'); o.value=v.value; o.textContent=v.label; sel.appendChild(o); });
  };
  add('year', [{value:'2011',label:'2011'},{value:'2012',label:'2012'}], 'both years');
  add('season', DATA.seasons.map(s => ({value:s,label:s})), 'all seasons');
  add('weather', DATA.weathers.map(w => ({value:w,label:w})), 'all weather');
  add('daytype', [{value:'working',label:'working day'},{value:'weekend',label:'weekend or holiday'}], 'both');
  add('metric', [{value:'total',label:'all riders'},{value:'registered',label:'registered'},{value:'casual',label:'casual'}]);
  el('year').value='all'; el('season').value='all'; el('weather').value='all'; el('daytype').value='all'; el('metric').value='total';
  ['year','season','weather','daytype','metric'].forEach(id => el(id).addEventListener('change', render));
  render();
}
init();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
