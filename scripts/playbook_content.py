"""Free STR AI journey page (/playbook): eight open steps, each with .md resources.

Original STR Booster content. Nothing on the page is gated. Resources live in
assets/kits/*.md. A resource file that still contains the line
"STATUS: placeholder" is shown as "Coming soon" with no download link; remove
that line once the file is written and the page links it on the next build.

Claude Skills with more than one file (a SKILL.md plus scripts, templates and
samples) live in skills/<slug>/ at the repository root, so they can be read on
GitHub. scripts/build-public.py zips each one to /skills/<slug>.zip, ready to
upload to Claude. A step resource written as "skill:<slug>" links that zip, and
shows "Coming soon" until skills/<slug>/SKILL.md exists.

The optional signup (newsletter_form, posted to netlify/functions/newsletter-signup.js)
unlocks the starter pack, /skills/strbooster-starter-pack.zip, built by build-public.py.
After any download, download-nudge.js offers the same pack in a small panel.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT_DIR = ROOT / 'assets' / 'kits'
SKILL_DIR = ROOT / 'skills'
GITHUB_SKILLS = 'https://github.com/scottygeneral/strbooster-cohost/tree/main/skills'
# Skills whose source of truth lives in another public repo. skills/<slug>/ here is a
# synced copy so the site can zip it; the GitHub link points at the original.
GITHUB_SKILL_OVERRIDES = {
    'ota-listing-copywriter': 'https://github.com/scottygeneral/str-booster-skills/tree/main/plugins/str-booster/skills/ota-listing-copywriter',
}
PLACEHOLDER_MARK = 'STATUS: placeholder'

PAINS = [
    ('“Not another app.”', 'You already juggle a PMS, a channel manager, a pricing tool and three inboxes. This journey adds no new app. It runs in Claude, one assistant you set up once.'),
    ('“The margins are too thin to experiment.”', 'Everything here is free. Each step is small, takes minutes, and pays you back in time before you move on.'),
    ('“I tried ChatGPT once and it was generic.”', 'Generic in, generic out. Steps 1 and 2 give Claude your guest, facts, goals and voice, so every answer after that is about your business.'),
    ('“I don’t want a robot talking to my guests.”', 'You stay in charge. Everything here drafts and checks. Refunds, complaints, safety and money always come back to a person.'),
    ('“I don’t know where to start.”', 'Start at step 1 and go in order. Each step builds on the one before, and you can stop at any point and keep what works.'),
    ('“I’m not technical.”', 'If you can write a guest message, you can do this. Every step is plain language, a prompt to copy and a file to download.'),
]

# David's journey order (Nov 23 2026; Jan 2 2027: know your guest first, no brand step, and the
# guest report and OTA distribution skills retired. OTA distribution is a prompt-only step).
# (anchor, title, the problem, what to do, copy-paste prompt, time, [(resource slug, resource name)])
JOURNEY = [
    ('guest', 'Know your guest',
     'You cannot market to everyone. Your reviews already tell you who loves your place most, and why.',
     ['Paste your last 30 to 50 reviews into Claude with the prompt below or the Review Insight kit.',
      'Find your happiest guest: why they came, who they came with, what they praised.',
      'Save that guest profile. It goes into your business brain in step 2 and drives every step after this.'],
     'Here are my latest reviews. Find the guests who were happiest: their trip purpose, group type and season. List the top five things they praise, with exact short quotes, and anything that comes up more than once as a problem. Do not invent quotes or counts.',
     '20 minutes',
     [('review-reply-and-insights', 'Review Reply + Insight Miner')]),
    ('brain', 'The brain: objectives and strategies',
     'AI with no goals and no facts gives random answers. Most hosts skip this step, then decide AI does not work.',
     ['Write down your goals for the next 12 months: revenue, occupancy, owners, time back.',
      'Add the guest profile from step 1, your properties, the numbers you watch and the rules you never break.',
      'Create one Claude project called “Business brain” and add that document. Every later step starts here.'],
     'Interview me one question at a time to build the “business brain” for my short-term rental business: my goals for the next 12 months, my properties, my guests and why they pick my place over a cheaper one nearby, the numbers I track, my voice and my rules. When we are done, write it as one clear document I can add to a Claude project. Do not invent anything I have not told you.',
     '45 minutes, once',
     [('skill:the-brain', 'The Brain skill')]),
    ('listings', 'Optimize your listings',
     'Most listings are written for the host, not the guest. The title, first photo and first two lines decide the click.',
     ['Run the Listing Audit for the guest you found in step 1.',
      'Make the free fixes first: title, photo order, opening lines, amenity names.',
      'Note your views and bookings now, then run the audit again in 30 days.'],
     'Audit this listing for my target guest. Score the title, first photo and photo order, opening lines, fit signals, amenities, objection handling, proof and house rules from 1 to 5 with evidence. Then give me the top five fixes, free ones first, and three rewritten titles.',
     '15 minutes per listing',
     [('listing-audit', 'Listing Audit'), ('skill:ota-listing-copywriter', 'OTA Listing Copywriter skill')]),
    ('distribution', 'OTA distribution',
     'One channel is one algorithm change away from an empty calendar. But every channel has its own guests, fees and rules, and the wrong one discounts your best nights.',
     ['Match the channels to your guest, your brand and your strategy: Airbnb, Vrbo, Booking.com, your own site, and niche ones like Whimstay for last-minute gaps.',
      'Write each channel its own first line for its own users, and keep every fact identical everywhere.',
      'Decide which nights open where: peak nights on the channels where you keep the most, soft nights and gaps on the rest, nothing below your floor.'],
     'Using my business brain and guest profile, research which booking channels fit this property, including niche ones. Score each on guest fit, brand fit, strategy fit, money kept after fees and effort. Recommend two or three core channels and at most two tests, say how to position the listing on each, and tell me which high-demand nights to open on which channel. Check current fees and event dates with sources. Never let a channel sell below my floor.',
     '1 hour, then quarterly',
     []),
    ('marketing', 'Marketing and sales',
     'No time for content, and past guests forgotten the day they check out. Your cheapest next booking is someone who already stayed.',
     ['Collect past-guest emails with consent, and send a short note each season.',
      'Turn real reviews and local events into posts. No stock phrases, no fake urgency.',
      'Answer every direct enquiry within five minutes, even with a holding reply.'],
     'Using my business brain and guest profile, write a four-week plan: one past-guest email and two social posts a week, each built only from the reviews, photos and local events I give you. Keep my voice. No discounts unless I ask for one.',
     '1 hour a month',
     [('skill:marketing-plan', 'Monthly Marketing Plan skill')]),
    ('revenue', 'Revenue management',
     'Prices left on autopilot, or panic-discounted. A calm weekly check beats both.',
     ['Export the next 90 days from your pricing tool or PMS.',
      'Run the Weekly Pricing Check: pace by week, orphan nights, a short watch list.',
      'Make one change per date range and log it, so you learn what works for your home.'],
     'Here are my next 90 nights: date, booked, price and minimum stay, plus my typical lead time and floor price. Show pace by week as ahead, on track or behind, list orphan nights, and give me a watch list of three to five date ranges with one suggested action each. Never invent market data.',
     '20 minutes a week',
     [('weekly-pricing-check', 'Weekly Pricing Check')]),
    ('owners', 'Owner acquisition',
     'For property managers and co-hosts: owner pitches all sound the same. Show the owner their home and their guests, not your logo.',
     ['Before the first call, build a “who will book your home” report for that owner.',
      'Send it as a one-page PDF with one line of context.',
      'Use the call to walk through it together, with real numbers from your pricing tool.'],
     'Prepare a one-page report titled “Who will book [owner]’s home” for this property: the main guest it can win and why, the three most likely guest types with when they come and what wins them, best and slowest seasons, and three low-cost changes you would make first. Do not invent revenue figures or results.',
     '15 minutes per owner',
     [('who-will-book-your-home-report', '“Who Will Book Your Home” Owner Report')]),
    ('experience', 'Guest experience',
     'The same twenty questions, every day, at every hour. Fast, warm, accurate replies are what five-star reviews are made of.',
     ['Set up the Guest Messaging Agent with your property facts.',
      'Draft every reply with it for two weeks, edit, and send yourself.',
      'Then automate only the safe questions: check-in, Wi-Fi, parking, directions. Keep money, complaints and safety with a person.'],
     'You are my guest messaging assistant. Using only the property facts I gave you, draft a reply to the guest message below in my voice, under 90 words. If it involves a refund, a complaint, damage, safety or anything not in my facts, start with “HOST NEEDED” and give me a holding reply instead.',
     '30 minutes to set up',
     [('skill:guest-experience', 'Guest Experience Storyboard skill'), ('guest-messaging-agent', 'Guest Messaging Agent')]),
]

# Answer-first copy. Each answer is short and self-contained so search engines and
# AI assistants can quote it as is. The FAQPage schema is read from the visible FAQ.
JOURNEY_ANSWER = ('The STR AI Journey is a free, eight-step system for running a short-term rental business '
                  'with Claude. Each step names one problem, gives you a prompt to copy and a Claude skill to '
                  'download, and builds on the step before it: know your guest first, then set up your business brain, '
                  'listings, channels, marketing, pricing, owners and guest experience.')
SKILLS_ANSWER = ('A Claude skill is a small folder of instructions, and sometimes scripts and templates, that '
                 'teaches Claude to do one job the same way every time. These skills cover short-term rental '
                 'work such as the business brain, listing copy, pricing checks, '
                 'marketing plan and guest experience. They are free and open on GitHub.')
JOURNEY_FAQ = [
    ('What is the STR AI Journey?', JOURNEY_ANSWER),
    ('Is it really free?', 'Yes. The journey, the prompts, the files and the emailed playbook are free. You do not need to sign up to use anything on this page.'),
    ('What order should I follow?', 'Go in order. Step 1 finds the guest who loves your place most. Step 2, the business brain, gives Claude your goals, numbers and rules, and every later skill reads it. Property managers who want more homes can jump to step 7 once steps 1 and 2 are done.'),
    ('How long does the journey take?', 'Step 1 takes about 20 minutes and step 2 about 45, once. Most other steps take 15 to 60 minutes to set up, then a few minutes each week or month to run.'),
    ('Why Claude?', 'One assistant, set up once with your facts, replaces a pile of single-purpose apps. Projects keep each property’s facts together, and Skills let Claude follow the same steps every time.'),
    ('Do I need a paid Claude plan?', 'You can start on the free plan. Projects, Skills and longer files work best on a paid Claude plan, which is what we use.'),
    ('Do I need to be technical?', 'No. Each step is plain language and a prompt to copy. Each file is a text file you upload. If you can write a guest message, you can use these.'),
    ('Will the AI reply to my guests on its own?', 'Not unless you set it up to. Everything here drafts first, with clear rules for when a person must step in. Automate only what you have tested.'),
]
SKILLS_FAQ = [
    ('What is a Claude skill?', SKILLS_ANSWER),
    ('How do I install a Claude skill?', 'Download the skill’s .zip without unzipping it. In Claude, open Settings, find Skills and upload the .zip. Then ask for the job in plain words and Claude uses the skill on its own.'),
    ('Are these skills free?', 'Yes. Every skill is free to download, use and change. There is no sign-up.'),
    ('Which skill should I start with?', 'Know your guest first (step 1 of the journey), then start with The Brain. It builds your business-brain.md file with your goals, numbers and rules, and the other skills read that file so their answers fit your business.'),
    ('Can I use a skill without uploading it?', 'Yes. Every skill is plain text. You can read SKILL.md on the site or on GitHub, and the single-file .md kits also work dropped into a Claude project.'),
    ('Can I change a skill to fit my business?', 'Yes. Edit the text in SKILL.md, zip the folder again and upload it. Every skill is open on GitHub, so you can see exactly what it tells Claude to do.'),
]



def resource_ready(slug):
    if slug.startswith('skill:'):
        path = SKILL_DIR / slug[6:] / 'SKILL.md'
    else:
        path = KIT_DIR / f'{slug}.md'
    return path.is_file() and PLACEHOLDER_MARK not in path.read_text(encoding='utf-8')


def frontmatter(text):
    """name and description from a SKILL.md or kit's YAML front matter."""
    meta = {}
    m = re.match(r'---\n(.*?)\n---', text, re.S)
    for line in (m.group(1).splitlines() if m else []):
        key, _, value = line.partition(':')
        meta[key.strip()] = value.strip().strip('"')
    return meta


def skill_files(slug):
    return sorted(p.relative_to(SKILL_DIR / slug).as_posix()
                  for p in (SKILL_DIR / slug).rglob('*') if p.is_file())


def resource_link(slug, name):
    if resource_ready(slug):
        return (f'<a class="pb-res" href="/assets/kits/{slug}.md" download data-kit="{slug}">'
                f'<span class="pb-res-type">.md</span><span class="pb-res-name">{html.escape(name)}</span>'
                f'<span class="pb-res-action">Download <span aria-hidden="true">↓</span></span></a>')
    return (f'<div class="pb-res pb-res-soon"><span class="pb-res-type">.md</span>'
            f'<span class="pb-res-name">{html.escape(name)}</span><span class="pb-res-action">Coming soon</span></div>')


def signup_form(form_id, heading_id, page='/playbook'):
    """The site's own newsletter form. netlify/functions/newsletter-signup.js
    forwards it to the HighLevel workflow's Inbound Webhook."""
    return newsletter_form(form_id, heading_id, page)


# The one question on every Starter Pack form (templates/home.html, render-pages.py and
# download-nudge.js carry the same markup). newsletter-signup.js accepts only these values, and
# signup.js offers the portfolio review to the two from 10 homes up.
HOMES_FIELD = ('<label class="sb-field"><span>How many homes do you manage?</span><select name="homes" required>'
               '<option value="">Choose one</option><option>None yet</option><option>1</option><option>2 to 4</option>'
               '<option>5 to 9</option><option>10 to 24</option><option>25 or more</option></select></label>')

# David's calendar, the same one Guest Intel uses for its portfolio review.
REVIEW_URL = 'https://links.strbooster.com/widget/bookings/david-scott-personal-calendar-8okvwr--s'
MANAGERS_STRIP = ('<section class="bx-section bx-managers" id="managers" aria-labelledby="managers-title"><div class="bx-wrap">'
                  '<div class="bx-card bx-panel bx-managers-band"><div><h2 id="managers-title">Manage 10 or more homes?</h2>'
                  '<p class="bx-sub">On a free call, we’ll show you which homes are losing the most bookings, which guests could '
                  'fill them, and what to change first. You keep the list, whether or not we work together.</p></div>'
                  f'<a class="bx-btn bx-btn-lg" href="{REVIEW_URL}" target="_blank" rel="noopener noreferrer" data-cta="managers-strip" aria-label="Review my portfolio (opens in a new tab)">'
                  'Review my portfolio</a></div></div></section>')

# Optional extras shown inside a step, by anchor. Never a requirement to carry on.
STEP_NOTES = {
    'guest': ('<p class="bx-step-note"><strong>Optional shortcut.</strong> No time to gather reviews? Paste your Airbnb link into '
              '<a href="https://guest-intel.strbooster.com/" target="_blank" rel="noopener noreferrer" data-cta="step-guest-intel" aria-label="STR Guest Intel (opens in a new tab)">STR Guest Intel '
              '<span aria-hidden="true">↗</span></a>, our own tool, and it '
              'profiles your best guest for you. The first three reports are free. Either way works: every later step runs without Guest Intel.</p>'),
}


def newsletter_form(form_id, heading_id, page):
    return f'''<form class="sb-signup" id="{form_id}" action="/.netlify/functions/newsletter-signup" method="post" aria-labelledby="{heading_id}" novalidate>
<div class="sb-signup-row">
<label class="sb-field"><span>First name</span><input type="text" name="first_name" autocomplete="given-name" maxlength="80" placeholder="Jamie"></label>
<label class="sb-field"><span>Email</span><input type="email" name="email" autocomplete="email" maxlength="254" placeholder="you@example.com" required></label>
{HOMES_FIELD}
<button type="submit" class="bx-btn sb-signup-btn">Send Me The Pack</button>
</div>
<input type="hidden" name="page" value="{page}"><input type="hidden" name="anchor" value="{form_id}">
<label class="sb-hp" aria-hidden="true">Leave this empty<input type="text" name="sb_trap" tabindex="-1" autocomplete="new-password" data-lpignore="true" data-1p-ignore></label>
<p class="sb-signup-status" role="status" aria-live="polite"></p>
<p class="pb-consent-note">One email when a new skill drops. Unsubscribe any time. <a href="/privacy.html">Privacy</a>.</p>
</form><script src="/signup.js" defer></script>'''


TITLE_CASE = {
    'brain': 'The Brain: Objectives And Strategies', 'guest': 'Know Your Guest',
    'listings': 'Optimize Your Listings', 'distribution': 'OTA Distribution', 'marketing': 'Marketing And Sales',
    'revenue': 'Revenue Management', 'owners': 'Scale Up: Win More Homes', 'experience': 'Guest Experience',
}
STAGES = [('Stage 1', 'Foundation.', 0, 2), ('Stage 2', 'Get Booked.', 2, 5), ('Stage 3', 'Grow.', 5, 8)]


def file_chip(slug, name):
    if slug.startswith('skill:'):
        skill = slug[6:]
        if resource_ready(slug):
            return (f'<a class="bx-file bx-file-skill" href="/skills/{skill}.zip" download data-kit="{skill}">'
                    f'{skill} · Claude skill .zip<span class="sr-only"> ({html.escape(name)})</span> <span aria-hidden="true">↓</span></a>')
        return f'<span class="bx-file bx-file-soon">{skill} skill · coming soon</span>'
    if resource_ready(slug):
        return (f'<a class="bx-file" href="/assets/kits/{slug}.md" download data-kit="{slug}">{slug}.md'
                f'<span class="sr-only"> ({html.escape(name)})</span> <span aria-hidden="true">↓</span></a>')
    return f'<span class="bx-file bx-file-soon">{slug}.md · coming soon</span>'


def tab(label, glyph='■', ident=''):
    idattr = f' id="{ident}"' if ident else ''
    return f'<p class="bx-tab"{idattr}><span aria-hidden="true">{glyph}</span>{html.escape(label)}</p>'


def journey_step(n, anchor, title, problem, todo, prompt, time, resources):
    items = ''.join(f'<li>{html.escape(t)}</li>' for t in todo)
    files = ''.join(file_chip(slug, name) for slug, name in resources)
    return (f'<li class="bx-step" id="step-{n}"><span class="bx-num" aria-hidden="true">{n}</span><div>'
            f'<h3 id="{anchor}">{html.escape(TITLE_CASE[anchor])}.</h3>'
            f'<p class="bx-meta">Step {n} of {len(JOURNEY)} · {html.escape(time)}</p>'
            f'<p>{html.escape(problem)}</p>'
            f'<ul class="bx-do">{items}</ul>{STEP_NOTES.get(anchor, "")}'
            f'<details class="bx-prompt"><summary>The prompt</summary>'
            f'<p id="prompt-{n}">{html.escape(prompt)}</p>'
            f'<button type="button" class="pb-copy" data-copy="prompt-{n}">Copy prompt</button></details>'
            + (f'<div class="bx-files">{files}</div>' if files else '') + '</div></li>')


def body():
    hero = ('<section class="bx-hero bx-hero-sub"><div class="bx-wrap">'
            '<div class="breadcrumb"><a href="/">Home</a> / The Journey</div>'
            '<h1>The Journey.</h1>'
            '<p class="bx-lede">Eight steps. Read the step, copy the prompt, take the file.</p>'
            f'<p class="bx-sub bx-answer">{html.escape(JOURNEY_ANSWER)}</p>'
            '<p class="bx-actions"><a class="bx-btn" href="#step-1" data-cta="journey-start">Start Step 1</a>'
            '<a class="bx-btn bx-btn-ghost" href="/skills.html" data-cta="journey-skills">All Skills</a>'
            '<a class="bx-btn bx-btn-ghost" href="#get-the-kits" data-cta="playbook-email">Get The Playbook</a></p>'
            '</div></section>')

    problem = ('<section class="bx-section" id="why"><div class="bx-wrap">' + tab('Before You Start', '▲')
               + '<div class="bx-card bx-panel"><h2>Here’s Why Most Hosts Haven’t.</h2><ul class="bx-list bx-list-wide">'
               + ''.join(f'<li><span class="bx-ico" aria-hidden="true">{g}</span><div><strong>{t}</strong><span>{html.escape(a)}</span></div></li>'
                         for g, t, (q, a) in zip(['▣', '$', '?'],
                             ['Not Another App.', 'The Margins Are Too Thin To Experiment.', 'I Tried ChatGPT Once. It Was Generic.'], PAINS[:3]))
               + '</ul><p class="bx-turn">So start small. Steps 1 and 2 take one evening, and everything after it gets easier.</p></div></div></section>')

    stages = ''
    for idx, (label, name, lo, hi) in enumerate(STAGES, 1):
        steps = ''.join(journey_step(i + 1, *JOURNEY[i]) for i in range(lo, hi))
        stages += ('<section class="bx-section"><div class="bx-wrap">' + tab(f'{label} · Steps {lo + 1} to {hi}', '▮', f'stage-{idx}')
                   + f'<div class="bx-card bx-panel"><h2>{name}</h2><ol class="bx-steps">{steps}</ol></div></div></section>')
    journey = ('<div id="kits"><div id="journey"></div>' + stages + '</div>')

    how = ('<section class="bx-section" id="how-files"><div class="bx-wrap">' + tab('How A File Works', '◆')
           + '<div class="bx-card bx-panel"><h2>Three Steps. One Evening.</h2><ul class="bx-list bx-list-wide">'
           '<li><span class="bx-ico" aria-hidden="true">1</span><div><strong>Open Claude.</strong><span>A free account is fine to start. Create one project for your business.</span></div></li>'
           '<li><span class="bx-ico" aria-hidden="true">2</span><div><strong>Add The File.</strong><span>A .zip is a Claude skill: upload it in Claude under Settings, Skills. A .md file goes into your project.</span></div></li>'
           '<li><span class="bx-ico" aria-hidden="true">3</span><div><strong>Fill In The Brackets.</strong><span>Answer its questions once with your real facts. Then use it every week.</span></div></li>'
           '</ul><p class="bx-small">Files marked “coming soon” are on the way. Use the prompt for that step until then.</p></div></div></section>')

    faq = ('<section class="bx-section" id="faq"><div class="bx-wrap">' + tab('Questions', '?')
           + '<div class="bx-card bx-panel"><h2>Fair Questions.</h2><div class="faq">'
           + ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in JOURNEY_FAQ)
           + '</div></div></div></section>')

    email = ('<section class="bx-section bx-last" id="get-the-kits"><div class="bx-wrap">' + tab('Email', '✉')
             + '<div class="bx-card bx-panel"><h2 id="pb-signup-heading">Get The Starter Pack.</h2>'
             '<p class="bx-sub">Every skill in one download, plus a setup checklist so you install them in the right order. Then one email when a new skill drops. No spam.</p>'
             + signup_form('pb-signup-form', 'pb-signup-heading') + '</div></div></section>')

    return '<div class="bx">' + hero + problem + journey + how + faq + email + '</div><script src="/playbook.js" defer></script><script src="/download-nudge.js" defer></script><script src="/motion.js" defer></script>'


def step_for(slug):
    for n, row in enumerate(JOURNEY, 1):
        if any(s == slug for s, _ in row[6]):
            return n, TITLE_CASE[row[0]]
    return None, ''


def catalog():
    """Every skill in journey order: (slug, title, description, zip slug, step, kind, ready).

    Multi-file skills come from skills/<slug>/; single-file kits from
    assets/kits/<slug>.md. build-public.py zips both kinds to /skills/<slug>.zip.
    """
    rows = []
    for n, row in enumerate(JOURNEY, 1):
        for slug, name in row[6]:
            ready = resource_ready(slug)
            if slug.startswith('skill:'):
                key = slug[6:]
                path = SKILL_DIR / key / 'SKILL.md'
                kind = 'skill'
            else:
                key = slug
                path = KIT_DIR / f'{slug}.md'
                kind = 'kit'
            meta = frontmatter(path.read_text(encoding='utf-8')) if ready else {}
            rows.append((key, name, meta.get('description', ''), n, TITLE_CASE[row[0]], kind, ready))
    return rows


def short(text, limit=230):
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def skill_card(key, name, desc, n, step_title, kind, ready):
    head = (f'<p class="bx-meta">Step {n} · {html.escape(step_title)}</p>'
            f'<h3>{html.escape(name)}</h3>')
    if not ready:
        return (f'<li class="bx-skill bx-skill-soon">{head}<p>On the way. Use the prompt for step {n} until then.</p>'
                f'<div class="bx-files"><span class="bx-file bx-file-soon">{key} · coming soon</span></div></li>')
    if kind == 'skill':
        files = skill_files(key)
        extra = (f'<p class="bx-small">{len(files)} files: ' + ', '.join(html.escape(f) for f in files) + '</p>')
        links = (f'<a class="bx-file bx-file-skill" href="/skills/{key}.zip" download data-kit="{key}">Download .zip <span aria-hidden="true">↓</span></a>'
                 f'<a class="bx-file" href="/skills/{key}/SKILL.md" target="_blank" rel="noopener">Read SKILL.md</a>'
                 f'<a class="bx-file" href="{GITHUB_SKILL_OVERRIDES.get(key, GITHUB_SKILLS + '/' + key)}" target="_blank" rel="noopener noreferrer">GitHub <span aria-hidden="true">↗</span></a>')
    else:
        extra = ''
        links = (f'<a class="bx-file bx-file-skill" href="/skills/{key}.zip" download data-kit="{key}">Download .zip <span aria-hidden="true">↓</span></a>'
                 f'<a class="bx-file" href="/assets/kits/{key}.md" download data-kit="{key}">.md file <span aria-hidden="true">↓</span></a>'
                 f'<a class="bx-file" href="https://github.com/scottygeneral/strbooster-cohost/blob/main/assets/kits/{key}.md" target="_blank" rel="noopener noreferrer">GitHub <span aria-hidden="true">↗</span></a>')
    return (f'<li class="bx-skill" id="skill-{key}">{head}<p>{html.escape(short(desc))}</p>{extra}'
            f'<div class="bx-files">{links}</div></li>')


def skills_body():
    rows = catalog()
    ready = sum(1 for r in rows if r[6])
    hero = ('<section class="bx-hero bx-hero-sub"><div class="bx-wrap">'
            '<div class="breadcrumb"><a href="/">Home</a> / <a href="/resources.html">Resources</a> / Skills</div>'
            '<h1>Skills.</h1>'
            f'<p class="bx-lede">{ready} free Claude skills for short-term rentals. Download one, upload it to Claude, and it does the job the same way every time.</p>'
            f'<p class="bx-sub bx-answer">{html.escape(SKILLS_ANSWER)}</p>'
            '<p class="bx-actions"><a class="bx-btn" href="#all-skills" data-cta="skills-browse">Browse The Skills</a>'
            f'<a class="bx-btn bx-btn-ghost" href="{GITHUB_SKILLS}" target="_blank" rel="noopener noreferrer" data-cta="skills-github">All Skills On GitHub ↗</a></p>'
            '</div></section>')

    install = ('<section class="bx-section" id="install"><div class="bx-wrap">' + tab('Install A Skill', '◆')
               + '<div class="bx-card bx-panel"><h2>Three Steps. Two Minutes.</h2><ul class="bx-list bx-list-wide">'
               '<li><span class="bx-ico" aria-hidden="true">1</span><div><strong>Download The .zip.</strong><span>Each skill is one .zip file. Don’t unzip it.</span></div></li>'
               '<li><span class="bx-ico" aria-hidden="true">2</span><div><strong>Upload It To Claude.</strong><span>In Claude, open Settings, find Skills, and upload the .zip. Turn on code execution if Claude asks, since some skills run a small script.</span></div></li>'
               '<li><span class="bx-ico" aria-hidden="true">3</span><div><strong>Just Ask.</strong><span>Say what you want, like “build my business brain” or “audit this listing.” Claude picks the skill up on its own.</span></div></li>'
               '</ul><p class="bx-small">Prefer to read first? Every skill is plain text. Open SKILL.md here or browse the folder on GitHub. The .md files also work dropped into a Claude project.</p></div></div></section>')

    cards = ''.join(skill_card(*r) for r in rows)
    grid = ('<section class="bx-section" id="all-skills"><div class="bx-wrap">' + tab('In Journey Order', '▮')
            + '<div class="bx-card bx-panel"><h2>Every Skill, Step By Step.</h2>'
            '<p class="bx-sub">They follow the eight steps of <a href="/playbook.html">the journey</a>. Know your guest first, then build The Brain: the other skills read the file it makes.</p>'
            f'<ol class="bx-skills">{cards}</ol></div></div></section>')

    email = ('<section class="bx-section bx-last" id="get-the-kits"><div class="bx-wrap">' + tab('Email', '✉')
             + '<div class="bx-card bx-panel"><h2 id="sk-signup-heading">Get The Starter Pack.</h2>'
             '<p class="bx-sub">Every skill in one download, plus a setup checklist so you install them in the right order. Then one email when a new skill drops. No spam.</p>'
             + signup_form('sk-signup-form', 'sk-signup-heading', '/skills') + '</div></div></section>')

    faq = ('<section class="bx-section" id="faq"><div class="bx-wrap">' + tab('Questions', '?')
           + '<div class="bx-card bx-panel"><h2>Skill Questions.</h2><div class="faq">'
           + ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in SKILLS_FAQ)
           + '</div></div></div></section>')

    return '<div class="bx">' + hero + grid + MANAGERS_STRIP + install + faq + email + '</div><script src="/playbook.js" defer></script><script src="/download-nudge.js" defer></script><script src="/motion.js" defer></script>'


# ---- Structured data and llms.txt, built from the same lists as the pages ----
SITE = 'https://strbooster.com'
JOURNEY_TIME = {'brain': 'PT45M', 'brand': 'PT30M', 'guest': 'PT20M', 'listings': 'PT15M', 'distribution': 'PT1H',
                'marketing': 'PT1H', 'revenue': 'PT20M', 'owners': 'PT15M', 'experience': 'PT30M'}


def _resource_url(slug):
    return f'{SITE}/skills/{slug[6:]}.zip' if slug.startswith('skill:') else f'{SITE}/assets/kits/{slug}.md'


def journey_schema():
    """HowTo for the eight steps on /playbook (ItemList order = journey order)."""
    url = SITE + '/playbook'
    steps = []
    for n, (anchor, _title, problem, todo, _prompt, _time, resources) in enumerate(JOURNEY, 1):
        steps.append({'@type': 'HowToStep', 'position': n, 'name': TITLE_CASE[anchor], 'url': f'{url}#step-{n}',
                      'text': problem + ' ' + ' '.join(todo),
                      'itemListElement': [{'@type': 'HowToDirection', 'position': i + 1, 'text': t}
                                          for i, t in enumerate(todo)]})
    return {'@type': 'HowTo', '@id': url + '#howto', 'name': 'The STR AI Journey: 8 steps to run a short-term rental business with Claude',
            'description': JOURNEY_ANSWER, 'url': url, 'inLanguage': 'en', 'isAccessibleForFree': True,
            'author': {'@id': SITE + '/#founder'}, 'publisher': {'@id': SITE + '/#organization'},
            'tool': [{'@type': 'HowToTool', 'name': 'Claude'}],
            'supply': [{'@type': 'HowToSupply', 'name': 'Your property facts, reviews and calendar'}],
            'step': steps}


def skills_schema():
    """ItemList of the free skills on /skills, each a CreativeWork by the founder."""
    url = SITE + '/skills'
    items = []
    for pos, (key, name, desc, n, step_title, kind, ready) in enumerate((r for r in catalog() if r[6]), 1):
        work = {'@type': 'CreativeWork', '@id': f'{url}#skill-{key}', 'name': name, 'description': short(desc, 300),
                'url': f'{url}#skill-{key}', 'inLanguage': 'en', 'isAccessibleForFree': True,
                'genre': 'Claude skill', 'about': f'Step {n} of the STR AI Journey: {step_title}',
                'author': {'@id': SITE + '/#founder'}, 'publisher': {'@id': SITE + '/#organization'},
                'isPartOf': {'@id': SITE + '/playbook#howto'},
                'encoding': {'@type': 'MediaObject', 'contentUrl': f'{SITE}/skills/{key}.zip', 'encodingFormat': 'application/zip'}}
        if kind == 'skill':
            work['codeRepository'] = f'{GITHUB_SKILLS}/{key}'
            work['@type'] = ['CreativeWork', 'SoftwareSourceCode']
            work['programmingLanguage'] = 'Markdown'
        items.append({'@type': 'ListItem', 'position': pos, 'item': work})
    return {'@type': 'ItemList', '@id': url + '#skills', 'name': 'Free Claude skills for short-term rentals',
            'numberOfItems': len(items), 'itemListOrder': 'https://schema.org/ItemListOrderAscending',
            'itemListElement': items}


def llms_txt(full=False):
    """llms.txt (and llms-full.txt) for AI assistants, generated so it never drifts from the site."""
    rows = [r for r in catalog() if r[6]]
    out = ['# STR Booster', '',
           '> STR Booster runs pricing and a weekly revenue plan for rental managers with 10 or more homes, to fill their quiet months. '
           'It also shares free growth systems for short-term rental hosts and property managers, built on Claude: '
           'an eight-step STR AI Journey and free, downloadable Claude skills. '
           'Founded by David Anthony Scott. A division of Green Door Hotel Inc.', '',
           'Key facts:', '',
           '- What it is: a free, open playbook and skill library for running a short-term rental (vacation rental, Airbnb, Vrbo) business with Claude.',
           '- Who it is for: hosts who run everything themselves, and property managers and co-hosts who want to win more homes.',
           '- Approach: learn the job, systematize it as a Claude skill with your own facts, and never do the same work twice.',
           f'- Managed service: for managers with 10 or more homes and too few bookings in the quiet months. It starts with a free portfolio review call, then a paid audit, then STR Booster runs pricing and the weekly revenue plan and reports the results. Details: {SITE}/#managed-service',
           '- Cost: the journey, prompts and skills are free, and so is the portfolio review call. The audit and managed service are paid. Downloads are ungated. An optional email list sends the full playbook and new skills.',
           '- Founder: David Anthony Scott, 300+ properties optimized, Cornell (eCornell) certificate in hotel real estate investments and asset management, author of Booked Solid.',
           '',
           '## Start here', '',
           f'- [Homepage]({SITE}/): what STR Booster is and who it is for.',
           f'- [The STR AI Journey]({SITE}/playbook): {JOURNEY_ANSWER}',
           f'- [Claude skills]({SITE}/skills): {SKILLS_ANSWER}',
           f'- [All skills on GitHub]({GITHUB_SKILLS}): source for every skill.',
           f'- [About David Anthony Scott]({SITE}/about): the founder\'s background, credentials and LinkedIn.',
           '', '## The eight steps', '']
    for n, row in enumerate(JOURNEY, 1):
        anchor, _t, problem, todo, prompt, time, resources = row
        out.append(f'{n}. [{TITLE_CASE[anchor]}]({SITE}/playbook#step-{n}) ({time}): {problem}')
        if full:
            out += [f'   - {t}' for t in todo]
            out.append(f'   - Prompt: "{prompt}"')
            out += [f'   - Download: [{name}]({_resource_url(slug)})' for slug, name in resources if resource_ready(slug)]
    out += ['', '## Claude skills (free downloads)', '']
    for key, name, desc, n, step_title, kind, ready in rows:
        read = f'{SITE}/skills/{key}/SKILL.md' if kind == 'skill' else f'{SITE}/assets/kits/{key}.md'
        line = f'- [{name}]({SITE}/skills/{key}.zip) (step {n}, {step_title}): {short(desc, 400 if full else 200)} Read it: {read}'
        out.append(line)
    out += ['', '## Questions', '']
    for q, a in (JOURNEY_FAQ + SKILLS_FAQ[1:] if full else JOURNEY_FAQ[:4] + SKILLS_FAQ[1:3]):
        out += [f'### {q}', '', a, '']
    out += ['## Guides and free tools', '',
            f'- [How to identify your ideal vacation rental guest]({SITE}/guest-positioning-guide)',
            f'- [Vacation rental pricing and marketing: a weekly plan]({SITE}/weekly-revenue-guide)',
            f'- [Short-term rental automation: where to start]({SITE}/automation-guide)',
            f'- [Owner pipeline blueprint]({SITE}/owner-pipeline-blueprint): six steps for hosts and property managers to win more property owners, with outreach templates and a GoHighLevel setup.',
            f'- [Guest Intel]({SITE}/guest-intel): free tool that identifies a rental\'s ideal guest.',
            f'- [52Rev]({SITE}/52rev): weekly revenue marketing planning (free beta waitlist).',
            f'- [All resources]({SITE}/resources)', '']
    if not full:
        out += ['## Optional', '', f'- [llms-full.txt]({SITE}/llms-full.txt): every step with its actions, prompt and downloads.', '']
    out += ['## Contact', '', '- Email: info@strbooster.com', '- Founder: https://davidanthonyscott.com',
            '- YouTube: https://www.youtube.com/@strbooster', '- Instagram: https://www.instagram.com/strbooster/',
            '- LinkedIn: https://www.linkedin.com/company/strbooster', '']
    return '\n'.join(out)
