#!/usr/bin/env python3
"""
git-wrapped: Turn any local Git repository into a shareable Year-in-Code HTML report.
Zero dependencies. 100% offline. Python 3.8+.
"""
import argparse
import collections
import datetime
import html
import json
import os
import subprocess
import sys


# Localized persona titles/descriptions, keyed by persona then language.
PERSONAS = {
    "ghost": {
        "en": ("Ghost Committer", "No commits found for this filter yet."),
        "zh": ("隐形贡献者", "在当前筛选条件下还没有找到任何提交。"),
    },
    "night": {
        "en": ("Night Owl Architect", "Your best code ships after dark, when the noise finally goes quiet."),
        "zh": ("夜猫子架构师", "当喧嚣退去、深夜万籁俱寂时，你最好的代码悄然上线。"),
    },
    "weekend": {
        "en": ("Weekend Warrior", "While others rest, you are out here shipping side quests."),
        "zh": ("周末战士", "当别人休息时，你仍在推进自己的支线任务。"),
    },
    "morning": {
        "en": ("Early Bird Builder", "Coffee in hand, PRs merged before lunch."),
        "zh": ("早鸟工匠", "手握咖啡，午饭前就已经合并了 PR。"),
    },
    "steady": {
        "en": ("Steady Shipper", "Consistent, disciplined, and relentlessly shipping."),
        "zh": ("稳健交付者", "持续、自律，从不懈怠地一路发布。"),
    },
}


# All UI copy for the generated report, keyed by language.
UI = {
    "en": {
        "lang_attr": "en",
        "weekdays": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "weekdays_short": ["Mon", "", "Wed", "", "Fri", "", ""],
        "months": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul",
                   "Aug", "Sep", "Oct", "Nov", "Dec"],
        "na": "N/A",
        "brand": "git-wrapped",
        "tag_fmt": "Year in Code · {year}",
        "seal": "Annual Persona",
        "peak_fmt": "Peak window: {day}, around {hour}",
        "unit_days": "days",
        "stat_commits": "Total Commits",
        "stat_net": "Net Lines",
        "stat_streak": "Longest Streak",
        "k_added": "Lines Added",
        "k_deleted": "Lines Removed",
        "k_active": "Active Days",
        "k_avg": "Avg / Active Day",
        "k_busiest": "Busiest Month",
        "k_friday": "After-5 Fridays",
        "sec_heat": "Contribution Year",
        "heat_cap": "{weeks} weeks · {active} active days",
        "heat_less": "Less",
        "heat_more": "More",
        "heat_title": "{date} · {n} commits",
        "sec_monthly": "Monthly Rhythm",
        "sec_hourly": "Hour of Day",
        "sec_exts": "Top File Types",
        "sec_files": "Most Edited Files",
        "sec_contrib": "Top Contributors",
        "edits_word": "edits",
        "commits_word": "commits",
        "times_word": "×",
        "hour_title_fmt": "{hour} · {n} commits",
        "no_ext": "No file stats",
        "no_files": "No files",
        "no_authors": "No authors",
        "footer_note": "Rendered locally · 100% offline · zero dependencies",
    },
    "zh": {
        "lang_attr": "zh-CN",
        "weekdays": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"],
        "weekdays_short": ["一", "", "三", "", "五", "", ""],
        "months": ["1月", "2月", "3月", "4月", "5月", "6月", "7月",
                   "8月", "9月", "10月", "11月", "12月"],
        "na": "无",
        "brand": "git-wrapped",
        "tag_fmt": "年度代码报告 · {year}",
        "seal": "年度开发者人设",
        "peak_fmt": "高峰时段：{day} {hour} 前后",
        "unit_days": "天",
        "stat_commits": "提交总数",
        "stat_net": "净增行数",
        "stat_streak": "最长连续",
        "k_added": "新增行数",
        "k_deleted": "删除行数",
        "k_active": "活跃天数",
        "k_avg": "活跃日均提交",
        "k_busiest": "最忙月份",
        "k_friday": "周五 17 点后提交",
        "sec_heat": "全年提交热力图",
        "heat_cap": "共 {weeks} 周 · {active} 个活跃日",
        "heat_less": "少",
        "heat_more": "多",
        "heat_title": "{date} · {n} 次提交",
        "sec_monthly": "每月节奏",
        "sec_hourly": "时段分布",
        "sec_exts": "主要文件类型",
        "sec_files": "改动最多的文件",
        "sec_contrib": "主要贡献者",
        "edits_word": "次修改",
        "commits_word": "次提交",
        "times_word": "×",
        "hour_title_fmt": "{hour} · {n} 次提交",
        "no_ext": "暂无文件统计",
        "no_files": "暂无文件",
        "no_authors": "暂无贡献者",
        "footer_note": "本地渲染 · 100% 离线 · 零依赖",
    },
}


# Static stylesheet kept as a plain string so its braces stay literal.
CSS_TEXT = r"""
:root{
  --bg:#0b0e0c; --bg-2:#0f1512;
  --ink:#f3f0e6; --muted:#9dab9a; --faint:#5e6f5c;
  --line:rgba(199,245,66,.18); --line-2:rgba(255,255,255,.07);
  --lime:#c7f542; --lime-2:#93cf27; --lime-soft:rgba(199,245,66,.10);
  --coral:#ff7d6b; --amber:#ffce54; --cyan:#5be6c6;
  --panel:rgba(255,255,255,.025);
  --mono:"JetBrains Mono","Fira Code","SF Mono","Cascadia Mono",ui-monospace,Menlo,Consolas,"Liberation Mono",monospace;
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,"Songti SC","STSong",serif;
  --body:"Optima","Avenir Next","Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{font-family:var(--body);color:var(--ink);background:var(--bg);line-height:1.55;-webkit-font-smoothing:antialiased;
  min-height:100vh;padding:clamp(16px,4vw,52px) clamp(14px,4vw,28px);position:relative;overflow-x:hidden}
body::before{content:"";position:fixed;inset:0;z-index:-3;background:
  radial-gradient(120% 90% at 10% -10%,rgba(199,245,66,.16),transparent 45%),
  radial-gradient(120% 90% at 102% 2%,rgba(91,230,198,.10),transparent 42%),
  radial-gradient(150% 120% at 50% 128%,rgba(255,125,107,.12),transparent 55%),
  linear-gradient(180deg,var(--bg-2),var(--bg))}
body::after{content:"";position:fixed;inset:0;z-index:-2;pointer-events:none;opacity:.045;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.grid-lines{position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:.6;
  background-image:linear-gradient(var(--line-2) 1px,transparent 1px),linear-gradient(90deg,var(--line-2) 1px,transparent 1px);
  background-size:46px 46px;
  -webkit-mask-image:radial-gradient(85% 55% at 50% 0%,#000,transparent);mask-image:radial-gradient(85% 55% at 50% 0%,#000,transparent)}
.wrap{max-width:1080px;margin:0 auto;position:relative}

/* Hero */
.hero{position:relative;border:1px solid var(--line);border-radius:24px;padding:clamp(24px,4vw,44px);overflow:hidden;
  background:linear-gradient(135deg,rgba(255,255,255,.055),rgba(255,255,255,.012));
  box-shadow:0 40px 90px -50px rgba(0,0,0,.95),inset 0 1px 0 rgba(255,255,255,.05)}
.kicker{font:600 12px/1 var(--mono);letter-spacing:.34em;text-transform:uppercase;color:var(--lime);display:inline-flex;align-items:center;gap:11px}
.kicker .dot{width:9px;height:9px;border-radius:2px;background:var(--lime);box-shadow:0 0 18px var(--lime);animation:pulse 2.4s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.4;transform:scale(.7)}}
.hero h1{font-family:var(--mono);font-weight:700;font-size:clamp(2.3rem,8.5vw,5.2rem);line-height:.94;letter-spacing:-.03em;margin:16px 0 0;word-break:break-word}
.hero .sub{max-width:48ch;margin-top:18px;color:var(--muted);font-size:clamp(1rem,2.3vw,1.2rem);font-family:var(--serif);font-style:italic}
.hero .sub b{color:var(--ink);font-style:normal;font-family:var(--mono);font-weight:600}
.seal{position:absolute;top:clamp(20px,4vw,38px);right:clamp(20px,4vw,40px);width:clamp(122px,17vw,176px);aspect-ratio:1;border-radius:50%;
  display:grid;place-content:center;text-align:center;transform:rotate(9deg);
  background:radial-gradient(circle at 50% 32%,rgba(199,245,66,.20),transparent 68%);
  border:2px solid var(--lime);box-shadow:inset 0 0 0 6px rgba(199,245,66,.06),0 0 46px -12px rgba(199,245,66,.6);animation:float 7s ease-in-out infinite}
.seal::before{content:"";position:absolute;inset:9px;border:1px dashed rgba(199,245,66,.4);border-radius:50%}
.seal-k{font:600 8.5px/1 var(--mono);letter-spacing:.22em;text-transform:uppercase;color:var(--lime);opacity:.9}
.seal-t{font-family:var(--serif);font-style:italic;font-weight:700;font-size:clamp(1rem,2.3vw,1.4rem);margin-top:8px;padding:0 14px;line-height:1.08}
.seal-y{font:600 10px/1 var(--mono);letter-spacing:.34em;color:var(--muted);margin-top:9px}
@keyframes float{0%,100%{transform:rotate(9deg) translateY(0)}50%{transform:rotate(9deg) translateY(-8px)}}

/* Big stats */
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:20px}
.stat{border:1px solid var(--line-2);border-radius:16px;padding:20px;background:var(--panel);position:relative;overflow:hidden}
.stat::before{content:"";position:absolute;left:0;top:0;width:3px;height:100%;background:var(--lime);opacity:.55}
.stat.c2::before{background:var(--coral)}.stat.c3::before{background:var(--cyan)}
.stat .label{font:600 11px/1 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.stat .value{font-family:var(--mono);font-weight:700;font-size:clamp(2.1rem,6.5vw,3.4rem);letter-spacing:-.03em;margin-top:12px;display:flex;align-items:baseline;gap:4px}
.stat .value .unit{font-size:.34em;color:var(--faint);letter-spacing:.05em}
.sign.pos{color:var(--lime)}.sign.neg{color:var(--coral)}
.s-accent .value{color:var(--lime)}.s-coral .value{color:var(--coral)}.s-cyan .value{color:var(--cyan)}

/* KPI strip */
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-top:14px}
.kpi{border:1px solid var(--line-2);border-radius:14px;padding:15px 16px;background:var(--panel)}
.kpi .label{font:600 10.5px/1.3 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--faint)}
.kpi .v{font-family:var(--mono);font-size:1.5rem;font-weight:700;margin-top:8px}
.kpi .v.gn{color:var(--lime)}.kpi .v.pk{color:var(--coral)}

/* Cards */
.card{border:1px solid var(--line-2);border-radius:18px;padding:clamp(16px,3vw,26px);margin-top:14px;
  background:linear-gradient(180deg,rgba(255,255,255,.045),rgba(255,255,255,.014))}
.card-head{display:flex;align-items:baseline;gap:12px;margin-bottom:20px;flex-wrap:wrap}
.card-head .idx{font:700 12px/1 var(--mono);color:var(--lime)}
.card-head h2{font:600 13px/1 var(--mono);letter-spacing:.2em;text-transform:uppercase}
.card-head .cap{margin-left:auto;font:500 11.5px/1 var(--mono);color:var(--faint)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.two .card{margin-top:0}
.two-wrap{margin-top:14px}

/* Heatmap */
.heat-scroll{overflow-x:auto;padding-bottom:6px;-ms-overflow-style:none;scrollbar-width:thin}
.heat-scroll::-webkit-scrollbar{height:8px}
.heat-scroll::-webkit-scrollbar-thumb{background:var(--line);border-radius:8px}
.heat-grid{display:flex;gap:10px;min-width:max-content}
.heat-labelcol{display:flex;flex-direction:column;gap:3px}
.heat-hdr-spacer{height:15px}
.heat-wd{height:13px;line-height:13px;font:500 9px/13px var(--mono);color:var(--faint);white-space:nowrap}
.heat-weeks{display:flex;gap:3px}
.heat-week{display:flex;flex-direction:column;gap:3px;animation:fade .5s both}
.heat-mo{height:15px;line-height:15px;font:500 9px/15px var(--mono);color:var(--faint);white-space:nowrap;min-width:13px}
.hcell{width:13px;height:13px;border-radius:3px;background:rgba(255,255,255,.05);transition:transform .12s ease}
.hcell.off{background:transparent}
.hcell.lv0{background:rgba(255,255,255,.06)}
.hcell.lv1{background:rgba(199,245,66,.26)}
.hcell.lv2{background:rgba(199,245,66,.48)}
.hcell.lv3{background:rgba(199,245,66,.72)}
.hcell.lv4{background:var(--lime)}
.hcell:not(.off):hover{transform:scale(1.4);box-shadow:0 0 0 2px var(--bg),0 0 14px var(--lime);position:relative;z-index:3}
.legend{display:flex;align-items:center;gap:5px;justify-content:flex-end;margin-top:14px;font:500 11px/1 var(--mono);color:var(--faint)}
.legend .hcell{cursor:default}

/* Bar charts */
.chart{display:flex;align-items:flex-end;gap:clamp(3px,1vw,7px);height:158px}
.col{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:8px;min-width:0}
.bar{width:100%;max-width:26px;border-radius:5px 5px 2px 2px;background:linear-gradient(180deg,var(--lime),var(--lime-2));
  transform-origin:bottom;animation:grow .85s cubic-bezier(.2,.8,.2,1) both;box-shadow:0 0 22px -10px var(--lime)}
.bar.h{background:linear-gradient(180deg,var(--cyan),#259c85);box-shadow:0 0 22px -10px var(--cyan)}
.col span{font:500 9.5px/1 var(--mono);color:var(--faint);height:12px;overflow:hidden}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes fade{from{opacity:0}to{opacity:1}}

/* Ranked lists */
.list{display:flex;flex-direction:column;gap:1px}
.row{display:grid;grid-template-columns:1fr auto;gap:8px 14px;align-items:center;padding:11px 8px;border-radius:10px;transition:background .18s}
.row:hover{background:var(--lime-soft)}
.row .name{font-family:var(--mono);font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.row .val{font:600 12px/1 var(--mono);color:var(--muted);white-space:nowrap}
.row .meter{grid-column:1/-1;height:3px;border-radius:3px;background:rgba(255,255,255,.06);overflow:hidden}
.row .meter i{display:block;height:100%;border-radius:3px;background:linear-gradient(90deg,var(--lime),var(--amber))}

/* Footer + reveal */
footer{margin-top:28px;padding-top:20px;border-top:1px solid var(--line-2);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;
  font:500 12px/1.4 var(--mono);color:var(--faint)}
footer .brand{color:var(--lime);letter-spacing:.05em}
.rise{opacity:0;animation:rise .75s cubic-bezier(.2,.8,.2,1) both}
@keyframes rise{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}

@media(max-width:720px){
  .two{grid-template-columns:1fr}
  .stats{grid-template-columns:1fr;gap:12px}
  .hero{text-align:center}
  .hero .sub{margin-left:auto;margin-right:auto}
  .seal{position:static;transform:none;margin:6px auto 0;animation:none;width:150px}
}
@media print{
  body{background:var(--bg);-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .bar,.heat-week,.rise{animation:none!important;opacity:1!important;transform:none!important}
  .seal{animation:none}.kicker .dot{animation:none}
}
"""

JS_TEXT = r"""
(function(){
  function run(){
    var nodes=document.querySelectorAll('[data-count]');
    for(var i=0;i<nodes.length;i++){(function(el){
      var target=parseFloat(el.getAttribute('data-count'));
      if(isNaN(target)){return;}
      if(!('requestAnimationFrame' in window)){return;}
      var dur=1250,t0=null;
      function step(ts){if(t0===null){t0=ts;}var p=Math.min((ts-t0)/dur,1);var e=1-Math.pow(1-p,3);
        el.textContent=Math.round(target*e).toLocaleString();
        if(p<1){requestAnimationFrame(step);}else{el.textContent=Math.round(target).toLocaleString();}}
      requestAnimationFrame(step);
    })(nodes[i]);}
  }
  if(document.readyState!=='loading'){run();}else{document.addEventListener('DOMContentLoaded',run);}
})();
"""


def run_git(repo, args):
    res = subprocess.run(
        ["git", "-C", repo] + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or f"git {' '.join(args)} failed")
    return res.stdout


def parse_repo(repo, year, author=None):
    cmd = [
        "log",
        f"--since={year}-01-01 00:00:00",
        f"--until={year}-12-31 23:59:59",
        "--date=iso-strict",
        "--pretty=format:===COMMIT===%H%x1f%an%x1f%ad%x1f%s",
        "--numstat",
    ]
    if author:
        cmd.append(f"--author={author}")
    raw = run_git(repo, cmd)
    commits = []
    cur = None
    for line in raw.splitlines():
        if line.startswith("===COMMIT==="):
            if cur:
                commits.append(cur)
            parts = line[len("===COMMIT==="):].split("\x1f")
            if len(parts) < 4:
                cur = None
                continue
            date_value = parts[2]
            if date_value.endswith("Z"):
                date_value = date_value[:-1] + "+00:00"
            dt = datetime.datetime.fromisoformat(date_value)
            cur = {
                "hash": parts[0],
                "author": parts[1],
                "dt": dt,
                "subject": parts[3],
                "added": 0,
                "deleted": 0,
                "files": [],
            }
        elif cur and "\t" in line:
            segs = line.split("\t")
            if len(segs) >= 3:
                a, d, path = segs[0], segs[1], segs[2]
                if a.isdigit():
                    cur["added"] += int(a)
                if d.isdigit():
                    cur["deleted"] += int(d)
                cur["files"].append(path)
    if cur:
        commits.append(cur)
    return commits


def compute_streak(dates):
    if not dates:
        return 0
    ordered = sorted(set(dates))
    best = cur = 1
    for i in range(1, len(ordered)):
        if (ordered[i] - ordered[i - 1]).days == 1:
            cur += 1
            best = max(best, cur)
        else:
            cur = 1
    return best


def classify_persona(hours, weekdays, total, lang="zh"):
    lang = lang if lang in PERSONAS["ghost"] else "zh"
    if not total:
        return PERSONAS["ghost"][lang]
    night = sum(hours[h] for h in list(range(22, 24)) + list(range(0, 5)))
    morning = sum(hours[h] for h in range(5, 11))
    weekend = weekdays[5] + weekdays[6]
    if night / total >= 0.30:
        key = "night"
    elif weekend / total >= 0.30:
        key = "weekend"
    elif morning / total >= 0.35:
        key = "morning"
    else:
        key = "steady"
    return PERSONAS[key][lang]


def build_html(repo_name, year, commits, lang="zh"):
    t = UI.get(lang, UI["zh"])
    total_commits = len(commits)
    total_added = sum(c["added"] for c in commits)
    total_deleted = sum(c["deleted"] for c in commits)
    net_lines = total_added - total_deleted
    dates = [c["dt"].date() for c in commits]
    active_days = len(set(dates))
    streak = compute_streak(dates)
    avg_per_day = round(total_commits / active_days, 1) if active_days else 0

    hours = collections.Counter(c["dt"].hour for c in commits)
    weekdays = collections.Counter(c["dt"].weekday() for c in commits)
    months = collections.Counter(c["dt"].month for c in commits)
    authors = collections.Counter(c["author"] for c in commits)
    ext_counter = collections.Counter()
    file_counter = collections.Counter()
    friday_late = 0
    for c in commits:
        if c["dt"].weekday() == 4 and c["dt"].hour >= 17:
            friday_late += 1
        for f in c["files"]:
            file_counter[f] += 1
            ext = os.path.splitext(f)[1].lower().lstrip(".") or "other"
            ext_counter[ext] += 1

    peak_hour = hours.most_common(1)[0][0] if hours else 0
    peak_day = t["weekdays"][weekdays.most_common(1)[0][0]] if weekdays else t["na"]
    persona_title, persona_desc = classify_persona(hours, weekdays, total_commits, lang)
    peak_text = t["peak_fmt"].format(day=peak_day, hour=f"{peak_hour:02d}:00")

    if months:
        bm, bc = months.most_common(1)[0]
        busiest_label = f"{t['months'][bm - 1]} · {bc:,}"
    else:
        busiest_label = t["na"]

    def fmt(n):
        return f"{n:,}"

    # --- Contribution heatmap ---
    daily = collections.Counter(dates)
    max_day = max(daily.values()) if daily else 0

    def level(n):
        if max_day <= 0 or n <= 0:
            return 0
        r = n / max_day
        return 1 if r <= 0.25 else 2 if r <= 0.5 else 3 if r <= 0.75 else 4

    start = datetime.date(year, 1, 1)
    end = datetime.date(year, 12, 31)
    grid_start = start - datetime.timedelta(days=start.weekday())
    weeks = []
    d = grid_start
    while d <= end:
        weeks.append([d + datetime.timedelta(days=i) for i in range(7)])
        d += datetime.timedelta(days=7)

    seen_months = set()
    week_html = []
    for wi, week in enumerate(weeks):
        in_year = [dd for dd in week if start <= dd <= end]
        mlabel = ""
        if in_year:
            first_m = in_year[0].month
            if first_m not in seen_months:
                mlabel = t["months"][first_m - 1]
            for dd in in_year:
                seen_months.add(dd.month)
        cells = []
        for dd in week:
            if not (start <= dd <= end):
                cells.append('<i class="hcell off"></i>')
                continue
            n = daily.get(dd, 0)
            cls = "lv0" if n == 0 else f"lv{level(n)}"
            date_str = dd.isoformat() if lang == "en" else f"{dd.year}年{dd.month}月{dd.day}日"
            title = html.escape(t["heat_title"].format(date=date_str, n=n))
            cells.append(f'<i class="hcell {cls}" title="{title}"></i>')
        week_html.append(
            f'<div class="heat-week" style="animation-delay:{wi * 10}ms">'
            f'<span class="heat-mo">{mlabel}</span>{"".join(cells)}</div>'
        )
    label_col = ('<div class="heat-labelcol"><span class="heat-hdr-spacer"></span>'
                 + "".join(f'<span class="heat-wd">{w}</span>' for w in t["weekdays_short"])
                 + "</div>")
    heat_html = (f'<div class="heat-scroll"><div class="heat-grid">{label_col}'
                 f'<div class="heat-weeks">{"".join(week_html)}</div></div></div>'
                 '<div class="legend"><span>' + t["heat_less"] + '</span>'
                 + "".join(f'<i class="hcell lv{i}"></i>' for i in range(5))
                 + '<span>' + t["heat_more"] + '</span></div>')

    # --- Monthly bars ---
    month_vals = [months[m] for m in range(1, 13)]
    max_m = max(month_vals) if any(month_vals) else 1
    month_bars = "".join(
        f'<div class="col" title="{html.escape(t["months"][i])}: {v}">'
        f'<div class="bar" style="height:{max(2, int(v / max_m * 100))}%;animation-delay:{i * 45}ms"></div>'
        f'<span>{t["months"][i]}</span></div>'
        for i, v in enumerate(month_vals)
    )

    # --- Hourly bars ---
    hour_max = max(hours.values()) if hours else 1
    hour_bars = "".join(
        f'<div class="col" title="{html.escape(t["hour_title_fmt"].format(hour=f"{h:02d}:00", n=hours[h]))}">'
        f'<div class="bar h" style="height:{max(2, int(hours[h] / hour_max * 100))}%;animation-delay:{h * 22}ms"></div>'
        f'<span>{h if h % 3 == 0 else ""}</span></div>'
        for h in range(24)
    )

    # --- Ranked lists ---
    top_exts = ext_counter.most_common(7)
    max_ext = top_exts[0][1] if top_exts else 1
    ext_rows = "".join(
        f'<div class="row"><span class="name">.{html.escape(ext)}</span>'
        f'<span class="val">{cnt:,} {t["edits_word"]}</span>'
        f'<span class="meter"><i style="width:{max(3, int(cnt / max_ext * 100))}%"></i></span></div>'
        for ext, cnt in top_exts
    ) or f'<div class="row"><span class="name">{t["no_ext"]}</span><span class="val">0</span></div>'

    top_files = file_counter.most_common(6)
    max_file = top_files[0][1] if top_files else 1
    file_rows = "".join(
        f'<div class="row"><span class="name">{html.escape(f)}</span>'
        f'<span class="val">{cnt:,}{t["times_word"]}</span>'
        f'<span class="meter"><i style="width:{max(3, int(cnt / max_file * 100))}%"></i></span></div>'
        for f, cnt in top_files
    ) or f'<div class="row"><span class="name">{t["no_files"]}</span><span class="val">0</span></div>'

    top_authors = authors.most_common(6)
    max_author = top_authors[0][1] if top_authors else 1
    author_rows = "".join(
        f'<div class="row"><span class="name">{html.escape(a)}</span>'
        f'<span class="val">{cnt:,} {t["commits_word"]}</span>'
        f'<span class="meter"><i style="width:{max(3, int(cnt / max_author * 100))}%"></i></span></div>'
        for a, cnt in top_authors
    ) or f'<div class="row"><span class="name">{t["no_authors"]}</span><span class="val">0</span></div>'

    net_sign = "+" if net_lines > 0 else ("−" if net_lines < 0 else "")
    net_cls = "pos" if net_lines > 0 else ("neg" if net_lines < 0 else "")
    heat_cap = t["heat_cap"].format(weeks=len(weeks), active=active_days)
    title_str = f"{html.escape(repo_name)} · {t['brand']} {year}"

    return f"""<!DOCTYPE html>
<html lang="{t['lang_attr']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<title>{title_str}</title>
<style>{CSS_TEXT}</style>
</head>
<body>
<div class="grid-lines" aria-hidden="true"></div>
<div class="wrap">

  <header class="hero rise">
    <span class="kicker"><span class="dot"></span>{html.escape(t['tag_fmt'].format(year=year))}</span>
    <h1>{html.escape(repo_name)}</h1>
    <div class="sub">{html.escape(persona_desc)}<br><b>{html.escape(peak_text)}</b></div>
    <div class="seal" aria-hidden="true">
      <span class="seal-k">{html.escape(t['seal'])}</span>
      <span class="seal-t">{html.escape(persona_title)}</span>
      <span class="seal-y">{year}</span>
    </div>
  </header>

  <section class="stats">
    <div class="stat s-accent rise" style="animation-delay:.08s">
      <div class="label">{t['stat_commits']}</div>
      <div class="value"><span data-count="{total_commits}">{fmt(total_commits)}</span></div>
    </div>
    <div class="stat c2 rise" style="animation-delay:.16s">
      <div class="label">{t['stat_net']}</div>
      <div class="value"><span class="sign {net_cls}">{net_sign}</span><span data-count="{abs(net_lines)}">{fmt(abs(net_lines))}</span></div>
    </div>
    <div class="stat c3 rise" style="animation-delay:.24s">
      <div class="label">{t['stat_streak']}</div>
      <div class="value"><span data-count="{streak}">{streak}</span><span class="unit">{t['unit_days']}</span></div>
    </div>
  </section>

  <section class="kpis rise" style="animation-delay:.3s">
    <div class="kpi"><div class="label">{t['k_added']}</div><div class="v gn">+{fmt(total_added)}</div></div>
    <div class="kpi"><div class="label">{t['k_deleted']}</div><div class="v pk">-{fmt(total_deleted)}</div></div>
    <div class="kpi"><div class="label">{t['k_active']}</div><div class="v">{active_days}</div></div>
    <div class="kpi"><div class="label">{t['k_avg']}</div><div class="v">{avg_per_day}</div></div>
    <div class="kpi"><div class="label">{t['k_busiest']}</div><div class="v">{html.escape(busiest_label)}</div></div>
    <div class="kpi"><div class="label">{t['k_friday']}</div><div class="v">{friday_late}</div></div>
  </section>

  <section class="card rise" style="animation-delay:.1s">
    <div class="card-head"><span class="idx">01</span><h2>{t['sec_heat']}</h2><span class="cap">{heat_cap}</span></div>
    {heat_html}
  </section>

  <div class="two two-wrap">
    <section class="card rise">
      <div class="card-head"><span class="idx">02</span><h2>{t['sec_monthly']}</h2></div>
      <div class="chart">{month_bars}</div>
    </section>
    <section class="card rise" style="animation-delay:.08s">
      <div class="card-head"><span class="idx">03</span><h2>{t['sec_hourly']}</h2></div>
      <div class="chart">{hour_bars}</div>
    </section>
  </div>

  <div class="two two-wrap">
    <section class="card rise">
      <div class="card-head"><span class="idx">04</span><h2>{t['sec_exts']}</h2></div>
      <div class="list">{ext_rows}</div>
    </section>
    <section class="card rise" style="animation-delay:.08s">
      <div class="card-head"><span class="idx">05</span><h2>{t['sec_contrib']}</h2></div>
      <div class="list">{author_rows}</div>
    </section>
  </div>

  <section class="card rise">
    <div class="card-head"><span class="idx">06</span><h2>{t['sec_files']}</h2></div>
    <div class="list">{file_rows}</div>
  </section>

  <footer>
    <span class="brand">{t['brand']} · {html.escape(repo_name)} · {year}</span>
    <span>{t['footer_note']}</span>
  </footer>

</div>
<script>{JS_TEXT}</script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Generate a Spotify-Wrapped-style HTML report for any Git repo.")
    parser.add_argument("repo", nargs="?", default=".", help="Path to local Git repository (default: current dir)")
    parser.add_argument("--year", type=int, default=datetime.date.today().year, help="Target year (default: current year)")
    parser.add_argument("--author", default=None, help="Filter commits by author name/email")
    parser.add_argument("--lang", choices=["en", "zh"], default="zh", help="Report language: zh (default, 中文) or en")
    parser.add_argument("-o", "--output", default=None, help="Output HTML file path")
    args = parser.parse_args()

    repo = os.path.abspath(args.repo)
    repo_name = os.path.basename(repo)
    commits = parse_repo(repo, args.year, args.author)
    out_path = args.output or f"git-wrapped-{args.year}.html"
    report = build_html(repo_name, args.year, commits, args.lang)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"Generated {out_path} ({len(commits)} commits analyzed for {repo_name} in {args.year}).")


if __name__ == "__main__":
    main()
