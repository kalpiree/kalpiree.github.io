#!/usr/bin/env python3
"""Build a small static academic website from the shared bibliography."""
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parent
DIST = ROOT
# GitHub Pages serves the prebuilt files directly from the repository root.
# Rebuilding writes only the four HTML pages and the empty .nojekyll marker.
(DIST / ".nojekyll").write_text("")
DATA = json.loads((ROOT / "content.json").read_text())
PUBS = DATA["publications"]
e = lambda value: escape(str(value), quote=True)

def link(url, label, cls=""):
    external = ' target="_blank" rel="noopener noreferrer"' if url.startswith("https:") else ""
    return f'<a href="{e(url)}" class="{e(cls)}"{external}>{e(label)}</a>'

def author_names(authors):
    rendered = []
    for author in authors:
        equal = author.endswith("*")
        name = author.rstrip("*")
        name = f"<strong>{e(name)}</strong>" if name == "Nitin Bisht" else e(name)
        rendered.append(name + ("<sup>*</sup>" if equal else ""))
    return ", ".join(rendered)

def publication(p, summary=False):
    paper_links = " ".join(link(v["url"],v["label"]) for v in p.get("links",[]))
    subtitle = e(p["venue"])
    if p.get("note"):
        subtitle += f'<span class="meta-separator">·</span><span class="paper-note">{e(p["note"])}</span>'
    desc = f'\n      <p class="paper-summary">{e(p["summary"])}</p>' if summary and p.get("summary") else ""
    searchable = " ".join([p["title"]," ".join(p["authors"]),p["venue"],p.get("tags","")])
    return f'''<article class="publication" id="paper-{e(p['id'])}" data-kind="{e(p['type'])}" data-search="{e(searchable)}">
      <h3>{e(p["title"])}</h3>
      <p class="authors">{author_names(p["authors"])}</p>
      <p class="paper-meta"><span>{subtitle}</span>{f'<span class="paper-links">{paper_links}</span>' if paper_links else ''}</p>{desc}
    </article>'''

def publication_list(kind, summary=False):
    return "".join(publication(p,summary) for p in PUBS if p["type"]==kind)

def heading(title, extra=""):
    return f'<div class="section-heading"><h2>{e(title)}</h2>{extra}</div>'

def row(title, place, date, description=""):
    return f'''<article class="record">
      <div class="record-heading"><h3>{e(title)}</h3><span class="record-date">{e(date)}</span></div>
      <p class="institution">{e(place)}</p>
      {f'<p>{e(description)}</p>' if description else ''}
    </article>'''

def sidebar(home):
    name = '<h1 class="profile-name">Nitin Bisht</h1>' if home else '<a class="profile-name" href="/">Nitin Bisht</a>'
    return f'''<aside class="profile" aria-label="Profile">
      {name}
      <a class="portrait-link" href="/" aria-label="Nitin Bisht home"><img class="portrait" src="/nitin-bisht.jpg" width="200" height="200" alt="Nitin Bisht"></a>
      <div class="profile-details">
      <p class="profile-role">PhD candidate<br><a href="https://www.uts.edu.au/" target="_blank" rel="noopener noreferrer">University of Technology Sydney</a><br><small>Expected completion in April 2027</small></p>
      <p class="profile-role">Visiting Researcher<br><a href="https://www.eduhk.hk/" target="_blank" rel="noopener noreferrer">The Education University of Hong Kong</a></p>
      <div class="profile-links">{link("mailto:"+DATA["email"],"Email")}{link(DATA["linkedin"],"LinkedIn")}{link("/nitin-bisht-cv.pdf","CV (PDF)")}</div>
      <div class="profile-block"><h2>Scholarships</h2><p>ARC Discovery PhD Fellowship and IRS Scholarship, University of Technology Sydney.</p></div>
      </div>
    </aside>'''

def page(slug, title, content, description):
    nav = []
    for path,label in [("","Home"),("publications","Publications"),("talks","Talks & teaching"),("cv","CV")]:
        href = "/"+(path+".html" if path else "")
        current=' aria-current="page"' if path==slug else ""
        nav.append(f'<a href="{href}"{current}>{e(label)}</a>')
    doc=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#163e60">
<meta property="og:title" content="{e(title)} · Nitin Bisht">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<title>{e(title)} · Nitin Bisht</title>
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css">
<script defer src="/site.js"></script>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<div class="site-shell">
{sidebar(home=not slug)}
<div class="content-column">
<nav class="top-nav" aria-label="Main navigation">{"".join(nav)}</nav>
<main id="main" tabindex="-1" class="{e(slug or 'home')}-page">{content}</main>
<footer class="site-footer"><span>© 2026 Nitin Bisht</span><span>Updated {e(DATA["updated"])}</span></footer>
</div>
</div>
</body>
</html>'''
    dest = DIST / (f"{slug}.html" if slug else "index.html")
    dest.write_text(doc)

profile = f'<p class="research-profile">{e(DATA["profile"])}</p>'
selected_ids=["align","care","frag","mida"]
selected="".join(publication(next(p for p in PUBS if p["id"]==pid),True) for pid in selected_ids)
home=f'''

<div class="introduction">{profile}</div>

<section>{heading("News")}
<ul class="news-list">
<li><time class="news-date" datetime="2026-11">Nov 2026</time><span>Our paper <a href="/publications.html#paper-hib-rec">HIB-Rec</a> was accepted for publication in IEEE TKDE.</span></li>
<li><time class="news-date" datetime="2026-11">Nov 2026</time><span>Named the individual winner of the <a href="/cv.html#awards">FEIT HDR Excellence Award</a> at UTS.</span></li>
<li><time class="news-date" datetime="2026-11">Nov 2026</time><span>Our paper <a href="/publications.html#paper-frag">FRAG</a> was accepted for an oral presentation at WSDM 2027.</span></li>
<li><time class="news-date" datetime="2026-11">Nov 2026</time><span>Gave an invited talk on <a href="/talks.html">managing uncertainty in personalized recommendation</a> at the ICDM 2026 STFG Workshop.</span></li>
<li><time class="news-date" datetime="2026-09">Sep 2026</time><span>Our paper <a href="/publications.html#paper-align">ALIGN-Rec</a> was accepted at NeurIPS 2026.</span></li>
<li><time class="news-date" datetime="2026-09">Sep 2026</time><span>Our paper <a href="/publications.html#paper-mida">MIDA</a> was accepted for publication in IEEE TKDE.</span></li>
</ul></section>
<section>{heading("Selected papers",'<a class="section-link" href="/publications.html">All publications</a>')}
{selected}
<p class="equal-note"><sup>*</sup> Equal contribution.</p>
</section>
'''
page("","Home",home,DATA["profile"])

publications=f'''
<header class="page-header"><h1>Publications</h1></header>
<div class="publication-tools">
<div class="publication-jumps"><a href="#peer-reviewed">Peer-reviewed publications</a><a href="#preprints">Preprints and manuscripts</a></div>
<label for="publication-search">Search publications</label>
<div class="search-row"><input id="publication-search" type="search" placeholder="Title, author, venue or topic" autocomplete="off"><button id="clear-search" type="button" hidden>Clear</button></div>
<p class="search-status" id="search-status" role="status" aria-live="polite"></p>
</div>
<section id="peer-reviewed" class="publication-section">{heading("Peer-reviewed publications")}
{publication_list("reviewed")}
</section>
<section id="preprints" class="publication-section">{heading("Preprints and manuscripts")}
{publication_list("preprint")}
</section>
<p class="empty-results" id="empty-results" hidden>No matching publications. Try another title, author, venue or topic.</p>
<p class="equal-note"><sup>*</sup> Equal contribution.</p>
'''
page("publications","Publications",publications,"Publications and preprints by Nitin Bisht on statistical machine learning, recommender systems and large language models.")

training = f'''<section>{heading("Professional development")}
{row("Technical Alignment Research Accelerator (TARA)","Participant · Hong Kong cohort","Sep–Dec 2026 · In progress","Technical AI safety training based on the ARENA curriculum, covering transformer architectures, mechanistic interpretability, reinforcement learning, and model evaluation.")}
<p>{link("https://www.taraprogram.org/","Programme")}</p></section>'''

ensur_paper = next(paper for paper in PUBS if paper["id"] == "ensur")
ensur_link = link(next(item["url"] for item in ensur_paper["links"] if item["label"] == "Paper"), ensur_paper["title"])
sydney_programme = link("https://www.eventbrite.com.au/e/ai-conference-paper-highlights-by-sydney-ai-meetup-tickets-1408705238289", "Programme")

talks=f'''
<header class="page-header"><h1>Talks &amp; teaching</h1></header>
<section class="section-card"><h2>Invited talks</h2>
<ul class="activity-list"><li><strong>November 2026.</strong> <em>Managing Uncertainty in Personalized Recommendation.</em> Invited talk, STFG Workshop, IEEE ICDM 2026. {link("https://icdm-2026-workshop.netlify.app/#nitin-bisht","Programme")}</li>
<li><strong>June 2025.</strong> Presented our ICML 2025 paper, <em>{ensur_link}</em>, at the Sydney AI Meetup, University of Sydney. {sydney_programme}</li></ul>
</section>
<section class="section-card"><h2>Teaching and service</h2>
<div class="subsection"><h3>Teaching</h3><p class="activity-context">Academic Tutor (casual), University of Technology Sydney, 2024–2026.</p>
<ul class="activity-list"><li>48024 Programming 2</li><li>41181 Information Security and Management</li></ul>
<p class="activity-context">Tutored 200+ students and led deployment of a student-support system serving 500+ students, reducing support response times to 20 minutes.</p></div>
<div class="subsection"><h3>Reviewing</h3><p class="activity-context">NeurIPS · ICML · ICLR · AAAI · KDD · WWW (The Web Conference)</p></div>
<div class="subsection"><h3>Professional development</h3>
<ul class="activity-list"><li><strong>{link("https://www.taraprogram.org/","Technical Alignment Research Accelerator (TARA)")}.</strong> Participant, Hong Kong cohort. September–December 2026 (in progress).</li></ul>
<p class="activity-context">ARENA-based technical AI safety training in transformers, mechanistic interpretability, reinforcement learning, and model evaluation.</p></div>
</section>
'''
page("talks","Talks & teaching",talks,"Invited talks, teaching and academic service by Nitin Bisht.")

education = row("PhD candidate in Artificial Intelligence","University of Technology Sydney","Expected completion: April 2027","Thesis: Advanced Statistical Approaches for Robust Recommender Systems.")
education += row("Medical Imaging and Informatics","IIT Kharagpur","","Thesis: Early Detection of Oral Cancer. Combined thermal imaging and clinical data for classification. DAAD KOSPIE exchange at Leibniz University Hannover.")
experience = row("Visiting Researcher","The Education University of Hong Kong","Jan 2026–present","Research on statistical risk control for sequential knowledge editing in large language models, alongside reliable recommendation and model adaptation.")
experience += row("Research Intern","L3S Research Center, Hannover","Oct 2022–Mar 2023","Used a gene-interaction network to constrain a PyTorch model trained on RNA sequencing data from patients with B-cell precursor acute lymphoblastic leukemia, identifying genes and expression thresholds associated with leukemia subtypes.")
experience += row("Software Developer","Zorang (GSPANN), Gurugram","Jul–Nov 2023","Automated classification and summarization of scanned documents in Python, reducing processing time by 90%. Wrote a scraper to categorize products and recover missing SKU data.")
experience += row("Academic Tutor (casual)","University of Technology Sydney","2024–2026","Tutored 200+ students in 48024 Programming 2 and 41181 Information Security and Management. Led deployment of a student-support system serving 500+ students, reducing support response times to 20 minutes.")
awards = """<ul class="compact-list"><li><strong>2026</strong> · FEIT HDR Excellence Award (Individual Winner), University of Technology Sydney.</li><li><strong>2023</strong> · ARC Discovery PhD Fellowship and IRS Scholarship, University of Technology Sydney.</li><li><strong>2023</strong> · Leibniz AI &amp; Security Fellowship, L3S Research Center.</li><li><strong>2022</strong> · DAAD Fellowship, German Academic Exchange Service.</li><li><strong>2020</strong> · Foundation for Excellence Scholarship and TITAN Merit Scholarship.</li></ul>"""
cv=f'''
<header class="page-header"><h1>Curriculum vitae</h1></header>
<div class="cv-downloads">
<a class="primary-link" href="/nitin-bisht-cv.pdf" download>Download academic CV (PDF)</a>
<a class="primary-link" href="/publications.html">Publications and preprints</a>
</div>
<section>{heading("Education")}{education}</section>
<section>{heading("Research and professional experience")}{experience}</section>
<section>{heading("Invited talks")}<p><strong>Managing Uncertainty in Personalized Recommendation.</strong> STFG Workshop, IEEE ICDM 2026. Invited talk, 12 November 2026. {link("https://icdm-2026-workshop.netlify.app/#nitin-bisht","Programme")}</p>
<p><strong>{ensur_link}.</strong> Invited presentation on our ICML 2025 paper at the Sydney AI Meetup, University of Sydney, 25 June 2025. {sydney_programme}</p></section>
{training}
<section id="awards">{heading("Fellowships and awards")}{awards}</section>
<section>{heading("Academic service")}<p>Reviewer for ICLR, ICML, NeurIPS, KDD, AAAI, and WWW (The Web Conference).</p></section>
<section>{heading("Technical skills")}
<dl class="skills-list"><div><dt>Programming</dt><dd>Python, C++, Java, Git</dd></div><div><dt>ML and data</dt><dd>PyTorch, scikit-learn, NumPy, pandas, OpenCV</dd></div><div><dt>Methods</dt><dd>Conformal prediction, statistical risk control, recommendation, retrieval-augmented generation, knowledge editing, machine unlearning, and parameter-efficient adaptation.</dd></div></dl>
</section>
'''
page("cv","Curriculum vitae",cv,"Nitin Bisht's academic CV, research and engineering experience, publications, talks, teaching and awards.")
print("Built Home, Publications, Talks and CV.")

