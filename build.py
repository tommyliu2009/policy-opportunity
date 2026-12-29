#!/usr/bin/env python3
"""政策商機解讀網 靜態網站產生器（維護：仁禾資訊管理）
讀取 data/policies.json，產生 index.html、robots.txt、sitemap.xml、llms.txt、CNAME。"""
import json, html, datetime, pathlib
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://web30.subsidyking.tw/"
DOMAIN = "web30.subsidyking.tw"
NAME = "政策商機解讀網"
ORG = "仁禾資訊管理"
COUNTIES = ["臺北市","新北市","桃園市","臺中市","臺南市","高雄市","基隆市","新竹市","嘉義市",
            "新竹縣","苗栗縣","彰化縣","南投縣","雲林縣","嘉義縣","屏東縣","宜蘭縣","花蓮縣",
            "臺東縣","澎湖縣","金門縣","連江縣"]
STAGES = ["正式公告開放", "前期規劃構想", "預算基線對照"]
STAGE_CLASS = {"正式公告開放": "st-open", "前期規劃構想": "st-plan", "預算基線對照": "st-base"}

E = lambda s: html.escape(str(s), quote=True)

def roc(d):
    if not d:
        return "未載明"
    y, m, dd = d[:10].split("-")
    tail = d[10:].strip()
    return f"{int(y)-1911}/{int(m)}/{int(dd)}" + (f" {tail}" if tail else "")

def main():
    data = json.loads((ROOT / "data" / "policies.json").read_text(encoding="utf-8"))
    cases = data["cases"]
    now = datetime.datetime.now(ZoneInfo("Asia/Taipei"))
    updated_iso = now.strftime("%Y-%m-%dT%H:%M:%S+08:00")
    updated_h = now.strftime("%Y/%m/%d %H:%M") + "（台北時間）"
    today = now.strftime("%Y-%m-%d")

    n_total = len(cases)
    n_open = sum(c["stage"] == "正式公告開放" for c in cases)
    n_plan = sum(c["stage"] == "前期規劃構想" for c in cases)
    n_base = sum(c["stage"] == "預算基線對照" for c in cases)
    covered = sorted({x for c in cases for x in c["counties"]}, key=COUNTIES.index)

    opp_types = []
    for c in cases:
        for t in c["opportunity_types"]:
            if t not in opp_types:
                opp_types.append(t)

    # ---- cards
    cards = []
    for c in cases:
        central = c["region"] == "中央" or not c["counties"]
        search = " ".join([c["title"], c["summary"], c["biz_interpretation"], " ".join(c["industries"]),
                           " ".join(c["counties"]), " ".join(c["opportunity_types"]), c["likely_agency"]])
        tags = "".join(f'<span class="tag">{E(x)}</span>' for x in c["counties"])
        if c["region"] == "中央":
            tags = '<span class="tag tag-central">中央部會</span>' + tags
        elif c["region"] == "跨縣市":
            tags = '<span class="tag tag-central">跨縣市</span>' + tags
        inds = "".join(f'<span class="tag tag-ind">{E(x)}</span>' for x in c["industries"])
        opps = "".join(f'<span class="tag tag-opp">{E(x)}</span>' for x in c["opportunity_types"])
        srcs = "".join(f'<li><a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["label"])}</a></li>' for s in c["sources"])
        dl = roc(c["deadline"]) if c["deadline"] else "無申請截止日（非受理中計畫或未公告）"
        cards.append(f'''<article class="card" id="{E(c["id"])}" data-region="{E(c["region"])}" data-counties="{E("|".join(c["counties"]))}" data-central="{1 if c["region"]=="中央" else 0}" data-stage="{E(c["stage"])}" data-opps="{E("|".join(c["opportunity_types"]))}" data-search="{E(search)}">
  <div class="card-top"><span class="badge {STAGE_CLASS[c["stage"]]}">{E(c["stage"])}</span><span class="region">{E(c["region"])}</span></div>
  <h3><a href="#{E(c["id"])}">{E(c["title"])}</a></h3>
  <div class="tags">{tags}{opps}{inds}</div>
  <p class="stage-note">{E(c["stage_note"])}</p>
  <p class="summary">{E(c["summary"])}</p>
  <dl class="meta">
    <div><dt>發布／宣布日期</dt><dd>{E(roc(c["announced_date"]))}</dd></div>
    <div><dt>截止</dt><dd>{E(dl)}</dd></div>
    <div class="wide"><dt>經費或規模</dt><dd>{E(c["budget_or_scale"])}</dd></div>
  </dl>
  <div class="biz"><h4>商機解讀與切入點</h4><p>{E(c["biz_interpretation"])}</p></div>
  <div class="split">
    <div><h4>可能對應局處／窗口</h4><p>{E(c["likely_agency"])}</p></div>
    <div><h4>正式承辦</h4><p>{E(c["confirmed_contact"])}</p></div>
  </div>
  <div class="caveat"><h4>查證提醒／證據缺口</h4><p>{E(c["evidence_caveats"])}</p></div>
  <div class="sources"><h4>官方來源</h4><ul>{srcs}</ul></div>
</article>''')

    # ---- matrix
    cells = []
    n_central = sum(1 for c in cases if c["region"] == "中央")
    cells.append(f'<button type="button" class="mx mx-central" data-filter-central="1"><span class="mx-name">中央部會</span><span class="mx-count">{n_central}</span></button>')
    for ct in COUNTIES:
        k = sum(1 for c in cases if ct in c["counties"])
        cls = "mx" + (" has" if k else " zero")
        cells.append(f'<button type="button" class="{cls}" data-filter-county="{E(ct)}"><span class="mx-name">{E(ct)}</span><span class="mx-count">{k}</span></button>')

    region_opts = ['<option value="">全部地區</option>', '<option value="中央">中央部會</option>'] + [f'<option value="{E(c)}">{E(c)}</option>' for c in COUNTIES]
    stage_opts = ['<option value="">全部階段</option>'] + [f'<option value="{E(s)}">{E(s)}</option>' for s in STAGES]
    opp_opts = ['<option value="">全部商機類型</option>'] + [f'<option value="{E(s)}">{E(s)}</option>' for s in opp_types]

    desc = "追蹤中央與全臺 22 縣市首長施政、政見與產業政策，將政策語言轉譯為補助、標案與商業模式的商機情報，並區分正式公告開放、前期規劃構想與預算基線對照。"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Organization", "@id": SITE + "#org", "name": ORG, "email": "tommyliu2009@gmail.com", "url": SITE},
            {"@type": "WebSite", "@id": SITE + "#site", "name": NAME, "url": SITE, "inLanguage": "zh-Hant-TW",
             "description": desc, "publisher": {"@id": SITE + "#org"}, "dateModified": today},
            {"@type": "CollectionPage", "@id": SITE + "#page", "name": NAME, "url": SITE, "inLanguage": "zh-Hant-TW",
             "isPartOf": {"@id": SITE + "#site"}, "publisher": {"@id": SITE + "#org"}, "dateModified": today,
             "mainEntity": {"@type": "ItemList", "numberOfItems": n_total,
                            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c["title"], "url": SITE + "#" + c["id"]} for i, c in enumerate(cases)]}},
        ],
    }

    page = f'''<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{NAME}｜把政策語言轉譯為補助、標案與商業模式商機</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#0f1b2d">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{SITE}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{NAME}｜政策轉譯為補助、標案與商業模式商機">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE}">
<meta property="og:locale" content="zh_TW">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{NAME}｜政策轉譯為補助、標案與商業模式商機">
<meta name="twitter:description" content="{E(desc)}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-7374EDFKBH"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-7374EDFKBH');</script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
:root{{--navy:#0f1b2d;--navy2:#172a45;--slate:#334155;--ink:#1e293b;--muted:#5b6b80;--line:#e3e7ee;--bg:#f6f7fa;--card:#fff;--gold:#c8963e;--gold2:#f3e6cc;--open:#0f766e;--openbg:#e3f4f1;--plan:#9a5b00;--planbg:#fdf0d8;--base:#4338ca;--basebg:#e9e8fb;}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif;color:var(--ink);background:var(--bg);line-height:1.7}}
a{{color:#1d4e89}}
.in{{max-width:1180px;margin:0 auto;padding:0 20px}}
header.top{{background:var(--navy);color:#fff;border-bottom:3px solid var(--gold)}}
.topbar{{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:16px 0;flex-wrap:wrap}}
.brand{{display:flex;align-items:center;gap:12px;color:#fff;text-decoration:none}}
.brand .mark{{width:42px;height:42px;border-radius:10px;background:linear-gradient(135deg,var(--gold),#e8c27a);color:var(--navy);display:grid;place-items:center;font-weight:800;font-size:20px}}
.brand b{{font-size:20px;letter-spacing:.04em;display:block}}
.brand small{{color:#c9d3e2;font-size:13px}}
.ad{{font-size:13px;line-height:1.55;color:#e6ebf3;border-left:2px solid var(--gold);padding-left:12px}}
nav.jump{{border-top:1px solid rgba(255,255,255,.08)}}
nav.jump .in{{display:flex;gap:18px;flex-wrap:wrap;padding-top:8px;padding-bottom:8px}}
nav.jump a{{color:#d6deea;text-decoration:none;font-size:14px}}
nav.jump a:hover{{color:#fff}}
.hero{{background:linear-gradient(160deg,var(--navy) 0%,var(--navy2) 70%,#1f3658 100%);color:#fff;padding:48px 0 40px}}
.hero h1{{font-size:clamp(28px,4vw,42px);line-height:1.25;margin:0 0 14px;letter-spacing:.02em}}
.hero h1 span{{color:#e8c27a}}
.hero p{{max-width:820px;color:#d9e0eb;font-size:17px;margin:0 0 10px}}
.kpis{{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-top:28px}}
.kpi{{background:rgba(255,255,255,.06);border:1px solid rgba(232,194,122,.35);border-radius:12px;padding:14px 16px}}
.kpi b{{display:block;font-size:28px;color:#f1d49a;line-height:1.2}}
.kpi span{{font-size:13px;color:#c9d3e2}}
.kpi.time b{{font-size:16px;padding-top:8px}}
section{{padding:40px 0}}
h2{{font-size:26px;margin:0 0 8px;color:var(--navy)}}
h2::after{{content:"";display:block;width:48px;height:3px;background:var(--gold);margin-top:8px;border-radius:2px}}
.lead{{color:var(--muted);margin:8px 0 20px}}
.filters{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px;display:grid;grid-template-columns:2fr 1fr 1fr 1fr auto;gap:12px;align-items:end;box-shadow:0 1px 2px rgba(15,27,45,.04)}}
.filters label{{display:block;font-size:13px;color:var(--muted);margin-bottom:4px}}
.filters input,.filters select{{width:100%;padding:10px 12px;border:1px solid #cfd6e0;border-radius:9px;font-size:15px;background:#fff;color:var(--ink)}}
.filters button{{padding:10px 16px;border-radius:9px;border:1px solid var(--navy);background:var(--navy);color:#fff;font-size:15px;cursor:pointer}}
.count{{margin:14px 0;color:var(--slate);font-size:15px}}
.count b{{color:var(--navy)}}
.active-filter{{display:inline-block;margin-left:8px;background:var(--gold2);color:#6b4a10;border-radius:999px;padding:2px 10px;font-size:13px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px;display:flex;flex-direction:column;gap:10px;box-shadow:0 1px 3px rgba(15,27,45,.05)}}
.card[hidden]{{display:none}}
.card-top{{display:flex;justify-content:space-between;align-items:center}}
.badge{{font-size:13px;font-weight:700;border-radius:999px;padding:3px 12px}}
.st-open{{background:var(--openbg);color:var(--open)}}
.st-plan{{background:var(--planbg);color:var(--plan)}}
.st-base{{background:var(--basebg);color:var(--base)}}
.region{{font-size:13px;color:var(--muted)}}
.card h3{{margin:0;font-size:20px;line-height:1.4}}
.card h3 a{{color:var(--navy);text-decoration:none}}
.card h4{{margin:0 0 4px;font-size:14px;letter-spacing:.03em}}
.tags{{display:flex;flex-wrap:wrap;gap:6px}}
.tag{{font-size:12px;border-radius:6px;padding:2px 8px;background:#eef2f7;color:#334155}}
.tag-central{{background:var(--navy);color:#fff}}
.tag-opp{{background:#fff7e6;color:#8a5a00;border:1px solid #f0dcb4}}
.tag-ind{{background:#f3f4f6;color:#4b5563}}
.stage-note{{margin:0;font-size:13px;color:var(--muted)}}
.summary{{margin:0}}
.meta{{display:grid;grid-template-columns:1fr 1fr;gap:8px 14px;margin:0;padding:10px 0;border-top:1px dashed var(--line);border-bottom:1px dashed var(--line)}}
.meta .wide{{grid-column:1/-1}}
.meta dt{{font-size:12px;color:var(--muted)}}
.meta dd{{margin:0;font-size:14px}}
.biz{{background:#fbf6ec;border-left:4px solid var(--gold);border-radius:8px;padding:12px 14px}}
.biz h4{{color:#7a5310}}
.biz p,.split p,.caveat p{{margin:0;font-size:15px}}
.split{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
.split>div{{background:#f4f6fa;border-radius:8px;padding:10px 12px}}
.split h4{{color:var(--navy)}}
.caveat{{background:#fff8f1;border:1px solid #f3dcc2;border-radius:8px;padding:10px 12px}}
.caveat h4{{color:#9a3412}}
.sources h4{{color:var(--slate)}}
.sources ul{{margin:0;padding-left:18px;font-size:14px}}
.sources li{{margin:2px 0;word-break:break-all}}
.empty{{display:none;padding:30px;text-align:center;color:var(--muted);background:#fff;border:1px dashed var(--line);border-radius:12px}}
.matrix{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}}
.mx{{border:1px solid var(--line);background:#fff;border-radius:12px;padding:12px 8px;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:2px;font:inherit}}
.mx:hover{{border-color:var(--gold)}}
.mx.on{{outline:3px solid var(--gold);border-color:var(--gold)}}
.mx-name{{font-size:15px;color:var(--navy);font-weight:600}}
.mx-count{{font-size:22px;font-weight:800;color:var(--gold)}}
.mx.zero .mx-count{{color:#b6bfcc}}
.mx.zero .mx-name{{color:#7b8798}}
.mx-central{{background:var(--navy)}}
.mx-central .mx-name{{color:#fff}}
.levels{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.level{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px}}
.level h3{{margin:8px 0;font-size:18px}}
.level p{{margin:0;font-size:15px;color:var(--slate)}}
.principles{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:8px 22px}}
.sisters{{display:flex;flex-wrap:wrap;gap:10px}}
.sisters a{{background:#fff;border:1px solid var(--line);border-radius:999px;padding:8px 16px;text-decoration:none;color:var(--navy);font-size:15px}}
.sisters a:hover{{border-color:var(--gold)}}
footer{{background:var(--navy);color:#c9d3e2;padding:28px 0;margin-top:20px;font-size:14px}}
footer .ad{{display:inline-block;margin-top:8px}}
footer p{{margin:4px 0}}
@media (max-width:960px){{.kpis{{grid-template-columns:repeat(3,1fr)}}.filters{{grid-template-columns:1fr 1fr}}.grid{{grid-template-columns:1fr}}.matrix{{grid-template-columns:repeat(4,1fr)}}.levels{{grid-template-columns:1fr}}}}
@media (max-width:560px){{.kpis{{grid-template-columns:repeat(2,1fr)}}.filters{{grid-template-columns:1fr}}.matrix{{grid-template-columns:repeat(3,1fr)}}.split,.meta{{grid-template-columns:1fr}}.hero{{padding:32px 0}}}}
</style>
</head>
<body>
<header class="top">
  <div class="in topbar">
    <a class="brand" href="./"><span class="mark" aria-hidden="true">政</span><span><b>{NAME}</b><small>政策轉譯・補助、標案與商業模式情報</small></span></a>
    <div class="ad">仁禾資訊管理<br><a href="mailto:tommyliu2009@gmail.com">tommyliu2009@gmail.com</a><br>Line 帳號: tommyliu2009</div>
  </div>
  <nav class="jump" aria-label="頁內導覽"><div class="in"><a href="#cases">政策商機案例</a><a href="#matrix">22 縣市追蹤矩陣</a><a href="#levels">查證原則與資料分級</a><a href="#sisters">姊妹站</a></div></nav>
</header>

<main>
<section class="hero">
  <div class="in">
    <h1>{NAME}<br><span>把政策語言，轉譯成可執行的商機情報</span></h1>
    <p>追蹤中央與全臺 22 縣市新任首長施政、政見與產業政策，將政策語言轉譯為企業與顧問可執行的「補助、標案與商業模式」商機情報。</p>
    <p>每一筆案例都附官方來源，並嚴格區分「已公告／已編預算」與「前期規劃構想」，避免把首長宣示或政見誤判為已核定的補助或標案。</p>
    <div class="kpis" aria-label="資料概況">
      <div class="kpi"><b>{n_total}</b><span>總案例數</span></div>
      <div class="kpi"><b>{n_open}</b><span>正式公告開放</span></div>
      <div class="kpi"><b>{n_plan + n_base}</b><span>前期規劃追蹤（含預算基線對照 {n_base}）</span></div>
      <div class="kpi"><b>{len(covered)}</b><span>涵蓋縣市數（另含中央部會）</span></div>
      <div class="kpi time"><b><time datetime="{updated_iso}">{E(updated_h)}</time></b><span>最後更新時間</span></div>
    </div>
  </div>
</section>

<section id="cases">
  <div class="in">
    <h2>政策商機案例</h2>
    <p class="lead">可用關鍵字、地區、政策階段與商機類型篩選；點選下方矩陣的縣市也會篩選這裡的清單。</p>
    <form class="filters" id="filters" role="search" aria-label="案例篩選">
      <div><label for="q">關鍵字搜尋</label><input id="q" type="search" placeholder="例如：無人機、AI、長照、補助"></div>
      <div><label for="region">縣市／中央</label><select id="region">{"".join(region_opts)}</select></div>
      <div><label for="stage">政策階段</label><select id="stage">{"".join(stage_opts)}</select></div>
      <div><label for="opp">商機類型</label><select id="opp">{"".join(opp_opts)}</select></div>
      <button type="reset" id="reset">重設</button>
    </form>
    <p class="count" aria-live="polite">符合條件：<b id="shown">{n_total}</b> / {n_total} 筆<span class="active-filter" id="activeFilter" hidden></span></p>
    <div class="grid" id="list">
{chr(10).join(cards)}
    </div>
    <p class="empty" id="empty">沒有符合條件的案例，請調整篩選或按「重設」。</p>
  </div>
</section>

<section id="matrix">
  <div class="in">
    <h2>全臺 22 縣市政策追蹤矩陣</h2>
    <p class="lead">數字為該縣市相關案例數（跨縣市案例會計入每一個相關縣市；中央部會案例另列）。點選任一格即可篩選案例清單；數字為 0 表示目前尚未收錄，不代表該縣市沒有政策。</p>
    <div class="matrix" id="matrixGrid">
      {"".join(cells)}
    </div>
  </div>
</section>

<section id="levels">
  <div class="in">
    <h2>查證原則與資料分級說明</h2>
    <p class="lead">本站只收錄能回到官方來源查核的內容；金額、期限與機關名稱一律以官方原文為準。</p>
    <div class="levels">
      <div class="level"><span class="badge st-open">正式公告開放</span><h3>已公告、可申請或受理中</h3><p>主管機關已發布公告或申請須知，有明確受理期間或截止日。申請前仍須確認經費是否用罄與資格細節。</p></div>
      <div class="level"><span class="badge st-plan">前期規劃構想</span><h3>首長宣示、政見或合作倡議</h3><p>例如就職致詞宣布啟動規劃、跨縣市 MOU。尚未核定預算、選址或招標，只能作為前瞻追蹤，不能當成已開放的補助或標案。</p></div>
      <div class="level"><span class="badge st-base">預算基線對照</span><h3>政見對照既有服務與預算</h3><p>以選舉公報政見對照既有服務與政府總預算。總預算是整體數字，不代表單一政見的專款。</p></div>
    </div>
    <div class="principles">
      <ul>
        <li>來源以政府機關網站（.gov.tw）公告、新聞稿、行政院公報與中選會選舉公報為主，每筆案例附原始連結。</li>
        <li>「可能對應局處／窗口」是依業務性質推定的追蹤方向；「正式承辦」只在官方公告載明時填寫，否則標示「尚未核實正式承辦」。</li>
        <li>「商機解讀與切入點」是顧問觀點的行動建議，不是機關承諾，也不代表任何企業符合申請資格。</li>
        <li>新聞稿中提到的既有經費（例如已爭取或已核定的研究中心經費）不等於新園區的預算，卡片中會特別註明。</li>
        <li>資料最後更新：{E(updated_h)}。政策變動快，實際申請以主管機關最新公告為準。</li>
      </ul>
    </div>
  </div>
</section>

<section id="sisters">
  <div class="in">
    <h2>姊妹站</h2>
    <div class="sisters">
      <a href="https://www.subsidyking.tw/">補助王</a>
      <a href="https://www.bidking.tw/">標案王</a>
      <a href="https://moneyflow.tw/">政府金流網</a>
      <a href="https://news.subsidyking.tw/">台灣政府補助新聞網</a>
      <a href="https://www.grantking.tw/">獎補助資訊網</a>
      <a href="https://home.subsidyking.tw/">總覽 home.subsidyking.tw</a>
    </div>
  </div>
</section>
</main>

<footer>
  <div class="in">
    <p><b>{NAME}</b>｜維護：仁禾資訊管理</p>
    <div class="ad">仁禾資訊管理<br><a href="mailto:tommyliu2009@gmail.com">tommyliu2009@gmail.com</a><br>Line 帳號: tommyliu2009</div>
    <p>本站為政策情報整理，非正式申請管道；內容以各主管機關公告為準。</p>
  </div>
</footer>

<script>
(function(){{
  var cards=[].slice.call(document.querySelectorAll('#list .card'));
  var q=document.getElementById('q'), region=document.getElementById('region'), stage=document.getElementById('stage'), opp=document.getElementById('opp');
  var shown=document.getElementById('shown'), empty=document.getElementById('empty'), active=document.getElementById('activeFilter');
  var centralOnly=false;
  function apply(){{
    var kw=q.value.trim().toLowerCase(), rg=region.value, st=stage.value, op=opp.value, n=0;
    cards.forEach(function(c){{
      var ok=true;
      if(kw && c.dataset.search.toLowerCase().indexOf(kw)<0) ok=false;
      if(centralOnly){{ if(c.dataset.central!=='1') ok=false; }}
      else if(rg==='中央'){{ if(c.dataset.central!=='1') ok=false; }}
      else if(rg){{ if(('|'+c.dataset.counties+'|').indexOf('|'+rg+'|')<0) ok=false; }}
      if(st && c.dataset.stage!==st) ok=false;
      if(op && ('|'+c.dataset.opps+'|').indexOf('|'+op+'|')<0) ok=false;
      c.hidden=!ok; if(ok) n++;
    }});
    shown.textContent=n; empty.style.display=n?'none':'block';
    document.querySelectorAll('.mx').forEach(function(b){{
      var on=false;
      if(b.dataset.filterCentral) on=centralOnly||region.value==='中央';
      else on=!centralOnly && region.value===b.dataset.filterCounty;
      b.classList.toggle('on',on);
    }});
    var label=centralOnly?'中央部會':(region.value||'');
    if(label){{active.hidden=false;active.textContent='地區：'+label;}}else{{active.hidden=true;}}
  }}
  ['input','change'].forEach(function(ev){{q.addEventListener(ev,apply);}});
  region.addEventListener('change',function(){{centralOnly=false;apply();}});
  stage.addEventListener('change',apply); opp.addEventListener('change',apply);
  document.getElementById('filters').addEventListener('reset',function(){{setTimeout(function(){{centralOnly=false;apply();}},0);}});
  document.querySelectorAll('.mx').forEach(function(b){{
    b.addEventListener('click',function(){{
      q.value=''; stage.value=''; opp.value='';
      if(b.dataset.filterCentral){{centralOnly=true;region.value='中央';}}
      else{{centralOnly=false;region.value=(region.value===b.dataset.filterCounty)?'':b.dataset.filterCounty;}}
      apply();
      document.getElementById('cases').scrollIntoView({{behavior:'smooth'}});
    }});
  }});
  apply();
}})();
</script>
</body>
</html>
'''
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    (ROOT / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{SITE}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>
</urlset>
''', encoding="utf-8")
    lines = [f"# {NAME}", "", f"> {desc}", "", f"- 網址：{SITE}", f"- 維護：{ORG}", "- 聯絡：tommyliu2009@gmail.com", "- Line 帳號: tommyliu2009",
             f"- 最後更新：{updated_h}", "", "## 資料分級", "",
             "- 正式公告開放：主管機關已公告受理，有明確期間或截止日。",
             "- 前期規劃構想：首長宣示、政見或合作倡議，尚未核定預算或招標。",
             "- 預算基線對照：以選舉公報政見對照既有服務與整體總預算。", "",
             f"## 案例（共 {n_total} 筆）", ""]
    for c in cases:
        lines.append(f"- [{c['title']}]({SITE}#{c['id']})｜{c['stage']}｜{c['summary']}")
        for s in c["sources"]:
            lines.append(f"  - 來源：[{s['label']}]({s['url']})")
    lines += ["", "## 姊妹站", "", "- [補助王](https://www.subsidyking.tw/)", "- [標案王](https://www.bidking.tw/)",
              "- [政府金流網](https://moneyflow.tw/)", "- [台灣政府補助新聞網](https://news.subsidyking.tw/)",
              "- [總覽 home.subsidyking.tw](https://home.subsidyking.tw/)", ""]
    (ROOT / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"built {n_total} cases; open={n_open} plan={n_plan} base={n_base} counties={len(covered)} {covered}")

if __name__ == "__main__":
    main()
