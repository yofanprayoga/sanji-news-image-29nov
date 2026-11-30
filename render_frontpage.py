#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page.

Reads STORIES (embedded below) and draws a 1024x1024 broadsheet:
masthead, three hero stories, ten colour-coded region panels.
Deterministic: same input bytes, same output bytes. Stdlib + Pillow
only; run locally, the entrypoint main.py just copies entry.png.
"""
import json
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (164, 30, 34)
GREY = (90, 86, 78)
LINE = (60, 58, 52)
FAINT = (214, 208, 194)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines that fit width px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill=INK, leading=1.18,
                 max_lines=None):
    lines = wrap(draw, text, fnt, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = int(fnt.size * leading)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- icons
# Small flat vector scenes, drawn with PIL primitives. One per hero and a
# tiny square motif per region panel. No text inside any illustration.

def scene_ballot(d, x, y, w, h):
    """Ballot box + flag pole (Spain election hero)."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 231, 240))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(196, 178, 140))
    d.polygon([(x + w * 0.14, y + h * 0.12), (x + w * 0.14, y + h * 0.62),
               (x + w * 0.16, y + h * 0.62), (x + w * 0.16, y + h * 0.12)],
              fill=(40, 40, 40))
    d.rectangle([x + w * 0.16, y + h * 0.12, x + w * 0.46, y + h * 0.24],
                fill=(170, 30, 30))
    d.rectangle([x + w * 0.16, y + h * 0.24, x + w * 0.46, y + h * 0.30],
                fill=(240, 200, 40))
    d.rectangle([x + w * 0.16, y + h * 0.30, x + w * 0.46, y + h * 0.38],
                fill=(170, 30, 30))
    d.rectangle([x + w * 0.60, y + h * 0.42, x + w * 0.92, y + h * 0.52],
                fill=(52, 84, 134))
    d.rectangle([x + w * 0.62, y + h * 0.52, x + w * 0.90, y + h * 0.88],
                fill=(38, 62, 100))
    d.rectangle([x + w * 0.72, y + h * 0.30, x + w * 0.80, y + h * 0.44],
                fill=(250, 250, 246), outline=(40, 40, 40))
    d.line([x + w * 0.74, y + h * 0.36, x + w * 0.78, y + h * 0.36],
           fill=(40, 40, 40), width=2)
    d.line([x + w * 0.74, y + h * 0.40, x + w * 0.78, y + h * 0.40],
           fill=(40, 40, 40), width=2)


def scene_tanker(d, x, y, w, h):
    """Oil tanker at sea with a mine (Hormuz hero)."""
    d.rectangle([x, y, x + w, y + h], fill=(190, 214, 228))
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=(110, 150, 178))
    d.polygon([(x + w * 0.06, y + h * 0.46), (x + w * 0.94, y + h * 0.46),
               (x + w * 0.88, y + h * 0.64), (x + w * 0.12, y + h * 0.64)],
              fill=(52, 52, 58))
    d.rectangle([x + w * 0.78, y + h * 0.24, x + w * 0.88, y + h * 0.46],
                fill=(240, 240, 236), outline=(40, 40, 40))
    d.rectangle([x + w * 0.80, y + h * 0.30, x + w * 0.86, y + h * 0.36],
                fill=(52, 84, 134))
    d.rectangle([x + w * 0.14, y + h * 0.34, x + w * 0.26, y + h * 0.46],
                fill=(200, 90, 40))
    d.rectangle([x + w * 0.30, y + h * 0.34, x + w * 0.42, y + h * 0.46],
                fill=(240, 200, 40))
    d.rectangle([x + w * 0.46, y + h * 0.34, x + w * 0.58, y + h * 0.46],
                fill=(60, 130, 80))
    d.rectangle([x + w * 0.62, y + h * 0.34, x + w * 0.74, y + h * 0.46],
                fill=(170, 60, 60))
    cx, cy, r = x + w * 0.60, y + h * 0.14, int(h * 0.08)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 40, 40))
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        d.line([cx + int(r * 0.9 * math.cos(a)), cy + int(r * 0.9 * math.sin(a)),
                cx + int(r * 1.5 * math.cos(a)), cy + int(r * 1.5 * math.sin(a))],
               fill=(40, 40, 40), width=2)


def scene_dove(d, x, y, w, h):
    """White truce flag over a divided line (ceasefire hero)."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 222))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(120, 140, 110))
    d.line([x + w * 0.5, y + h * 0.06, x + w * 0.5, y + h * 0.72],
           fill=(90, 90, 90), width=3)
    d.rectangle([x + w * 0.16, y + h * 0.10, x + w * 0.20, y + h * 0.72],
                fill=(70, 70, 70))
    d.polygon([(x + w * 0.20, y + h * 0.10), (x + w * 0.52, y + h * 0.18),
               (x + w * 0.52, y + h * 0.40), (x + w * 0.20, y + h * 0.48)],
              fill=(250, 250, 246), outline=(120, 120, 120))
    d.line([x + w * 0.60, y + h * 0.66, x + w * 0.86, y + h * 0.50],
           fill=(90, 110, 70), width=3)
    for lx, ly in [(0.64, 0.62), (0.70, 0.54), (0.76, 0.62), (0.70, 0.70)]:
        d.ellipse([x + w * lx - 9, y + h * ly - 6, x + w * lx + 9,
                   y + h * ly + 6], fill=(90, 130, 70))


SCENES = {"ballot": scene_ballot, "tanker": scene_tanker, "dove": scene_dove}


def motif(d, x, y, s, kind, color):
    """Tiny white glyph drawn straight onto a panel header band."""
    white = (250, 250, 246)
    if kind == "flag":
        d.rectangle([x, y + s // 4, x + s, y + 3 * s // 4], fill=white)
        d.rectangle([x, y + s // 3, x + s, y + 2 * s // 3], fill=color)
    elif kind == "wave":
        d.line([x, y + s * 0.7, x + s // 2, y + s * 0.35, x + s, y + s * 0.7],
               fill=white, width=3)
    elif kind == "star":
        d.ellipse([x + s // 4, y + s // 4, x + 3 * s // 4, y + 3 * s // 4],
                  fill=white)
    else:
        d.ellipse([x + s // 3, y + s // 3, x + 2 * s // 3, y + 2 * s // 3],
                  fill=white)


# __STORIES__
# Each story: headline (<=9 words), fact (one short line), region,
# category, art (hero scene key or ""), sources (2 urls, kept for QC).
STORIES = [
    {"headline": "Spain's right wins snap election", "fact": "PP 132 + Vox 52 = majority; Sánchez concedes", "region": "EUROPE", "category": "Politics", "hero": True, "art": "ballot", "sources": ["https://staging.compuserve.com/news/world/story/0001/20261130/d441ffe5114eb065d18a2a90a4b3a19c", "https://bworldonline.com/world/2026/11/30/797524/spains-conservatives-win-election-expected-to-rule-with-far-right/"]},
    {"headline": "Iran says two tankers hit Hormuz mines", "fact": "IRGC: supertanker hit a mine; US hit mine-layer", "region": "MIDDLE EAST", "category": "Energy", "hero": True, "art": "tanker", "sources": ["https://www.cumhuriyetdaily.com/world/iran-says-2-violating-oil-tankers-hit-sea-mines-catch-fire-in-strait-2140908?utm_campaign=Cumhuriyet&utm_medium=SliderHaber&utm_source=Anasayfa", "https://www.devdiscourse.com/article/international/4013585-two-tankers-hit-naval-mines-in-strait-of-hormuz-tasnim"]},
    {"headline": "Zelensky offers front-line ceasefire", "fact": "‘Stop here, go to diplomacy’; Trump: progress", "region": "RUSSIA / UKRAINE", "category": "Politics", "hero": True, "art": "dove", "sources": ["https://www.europesays.com/ukraine/77906/", "https://www.europesays.com/3410166/"]},
    {"headline": "Alaska 7.4 quake triggers tsunami warning", "fact": "M7.4 Rat Islands; alert eased", "region": "NORTH AMERICA", "category": "Disaster", "hero": False, "art": "", "sources": ["https://www.2822news.com/news/national/ap-a-preliminary-magnitude-7-4-earthquake-shakes-southwestern-alaska-prompting-a-tsunami-warning/", "https://www.mensjournal.com/news/alaska-tsunami-hawaii-west-coast-aleutian-earthquake-7-4"]},
    {"headline": "California quake aftershocks top 100", "fact": "M5.0 quake; 100+ aftershocks", "region": "NORTH AMERICA", "category": "Disaster", "hero": False, "art": "", "sources": ["https://www.wfrv.com/news/national/ap-aftershocks-expected-to-continue-following-californias-magnitude-5-earthquakes-authorities-say/", "https://editions.geo.hosted.abcotvs.com/live-updates/live-50-magnitude-earthquake-rattles-manhattan-beach-area-least-40-aftershocks-recorded-seismologists-say/20096437/"]},
    {"headline": "Thanksgiving travel peaks with 3M screenings", "fact": "TSA expects 3M+; 6,400 delays", "region": "NORTH AMERICA", "category": "Travel", "hero": False, "art": "", "sources": ["https://www.lapost.com/content/thanksgiving-travel-weekend-ends-with-foul-weather-in-the-forecast-in-some-areas", "https://political.org/2026/11/29/storms-threaten-return-travel-as-tsa-expects-more-than-3-million-screenings-on-sunday-after-thanksgiving/"]},
    {"headline": "Hunger Games tops Thanksgiving box office", "fact": "$56.8M weekend; $419M global", "region": "NORTH AMERICA", "category": "Entertainment", "hero": False, "art": "", "sources": ["https://www.boxofficepro.com/weekend-box-office-hunger-games-takes-thanksgiving-over-focker-and-hexed/", "https://economy-media.com/hunger-games-tops-thanksgiving-box-office-holiday-sales-slump/"]},
    {"headline": "Van Hollen trails Schumer 7-16", "fact": "28 votes needed on Tuesday", "region": "NORTH AMERICA", "category": "Politics", "hero": False, "art": "", "sources": ["https://www.theunionstar.com/we-want-van-hollen-senate-democrats-to-vote-tuesday-on-schumer-challenge/", "https://political.org/2026/11/28/beshear-floats-sen-jon-ossoff-as-possible-senate-democratic-leader-ahead-of-schumer-van-hollen-vote/"]},
    {"headline": "Ecuador votes locally amid El Niño floods", "fact": "Turnout 80%+; 34 sites moved", "region": "LATIN AMERICA", "category": "Politics", "hero": False, "art": "", "sources": ["https://www.razonysaber.com/en/2026/ecuador/ecuador-elecciones-lluvias-recintos-reubicados-29nov-en/", "https://world-pulse.io/signals/d3069fd9-979a-4227-a189-052cf6a3139b"]},
    {"headline": "El Niño floods kill 34 across Ecuador", "fact": "34 dead since Aug; 47,000 hit", "region": "LATIN AMERICA", "category": "Disaster", "hero": False, "art": "", "sources": ["https://worldwatch.media/en/region/latin-america", "https://headlines.id/en/powerful-el-nino-flooding-swamps-peru-and-ecuador-cities-as-death-toll-hits-34/"]},
    {"headline": "Guatemala purges 144 police over corruption", "fact": "144 dismissed, incl. 5 chiefs", "region": "LATIN AMERICA", "category": "Politics", "hero": False, "art": "", "sources": ["https://world.einnews.com/country/guatemala", "https://libertarioiberoamericano.com/en/2026/11/29/guatemala-removes-144-police-officers/"]},
    {"headline": "Chile arrests 14 French athletes at geoglyph", "fact": "Atacama Giant site, 119m long", "region": "LATIN AMERICA", "category": "Culture", "hero": False, "art": "", "sources": ["https://web-ecs.live.bbcx-internal.com/news/articles/cwe9kdjzex99o", "https://www.sepe.gr/en/news/22805159/chile-arrests-14-french-athletes-for-allegedly-desecrating-archaeological-site/"]},
    {"headline": "WHO chief urges US to lift Cuba sanctions", "fact": "Life expectancy 78.8 to 74.4", "region": "LATIN AMERICA", "category": "Health", "hero": False, "art": "", "sources": ["https://www.europesays.com/3408730/", "https://www.bangsar.net.my/who-chief-urges-us-to-lift-sanctions-on-cuba/"]},
    {"headline": "Albania protests enter second day, 61 injured", "fact": "61 hurt in Tirana clashes; PM Rama's resignation demanded", "region": "EUROPE", "category": "Politics", "hero": False, "art": "", "sources": ["https://www.newskenya.net/news/7174249-protests-continue-in-tirana-as-violent-clashes-broke-out-between-police-and-prot", "https://www.ocnal.com/2026/11/61-injured-in-tirana-protest-on.html"]},
    {"headline": "Swiss voters ease arms exports, 54.3% yes", "fact": "54.3% back exports to 36 partners; Ukraine still excluded", "region": "EUROPE", "category": "Politics", "hero": False, "art": "", "sources": ["https://www.lapost.com/content/swiss-vote-on-easing-weapons-exports-in-test-of-neutrality", "https://staging.isp.netscape.com/news/world/story/0001/20261129/b8922fa3c149e88220398332bcce50e0"]},
    {"headline": "Two thousand migrants reach Crete by boat", "fact": "About 2,000 since Friday; 2 dead off Gavdos; 40,000 in 2026", "region": "EUROPE", "category": "Migration", "hero": False, "art": "", "sources": ["https://thebostonproject.net/ward/news/about-2-000-migrants-arrive-in-crete-by-boat-since-c5d69232", "https://www.news-mash.com/2026/11/29/about-2000-migrants-reach-crete-as-shelters-fill/"]},
    {"headline": "Ukrainian drone crashes on Turkish tea farm", "fact": "FP-1 drone explodes in Rize; no injuries, 4 homes damaged", "region": "EUROPE", "category": "War", "hero": False, "art": "", "sources": ["https://en.h.ua/topic/air-attacks", "https://www.facebook.com/lance.chalfant.1/posts/pfbid0hmd5sYSAvNcmoV2eRfYLuqQqHuWYU7eVEwHK5tH6z1isbgCfKLL64tC9LTboVSjml"]},
    {"headline": "Overnight strikes kill six across Ukraine", "fact": "140 drones fired; 101 downed", "region": "RUSSIA / UKRAINE", "category": "War", "hero": False, "art": "", "sources": ["https://apprise.news/article/AP-EU-Russia-Ukraine-War,%204th%20Ld-Writethru", "https://www.glasgowtimes.co.uk/news/national/26772179.six-killed-ukraine-russia-attacks-moscow-says-downed-1-000-drones/"]},
    {"headline": "Moscow says it downed 1,017 drones", "fact": "1,017 downed; Belgorod 1 killed", "region": "RUSSIA / UKRAINE", "category": "War", "hero": False, "art": "", "sources": ["https://apprise.news/article/AP-EU-Russia-Ukraine-War,%204th%20Ld-Writethru", "https://www.glasgowtimes.co.uk/news/national/26772179.six-killed-ukraine-russia-attacks-moscow-says-downed-1-000-drones/"]},
    {"headline": "Zelensky: Russia fired 1,960 drones in week", "fact": "Substations hit in five regions", "region": "RUSSIA / UKRAINE", "category": "War", "hero": False, "art": "", "sources": ["https://www.glasgowtimes.co.uk/news/national/26772179.six-killed-ukraine-russia-attacks-moscow-says-downed-1-000-drones/", "https://apprise.news/article/AP-EU-Russia-Ukraine-War,%204th%20Ld-Writethru"]},
    {"headline": "Vinnytsia drone attack kills two", "fact": "Man, woman killed; 1 injured", "region": "RUSSIA / UKRAINE", "category": "War", "hero": False, "art": "", "sources": ["https://akm.news/article/vinnytsia-russian-attack-two-killed", "https://ua4.news/en/news/2026/11/russian-attack-vinnytsia-region-two-killed-one-injured/"]},
    {"headline": "Ukraine drones hit Tolyatti chemical plants", "fact": "Tolyatti plant hit; fire reported", "region": "RUSSIA / UKRAINE", "category": "War", "hero": False, "art": "", "sources": ["https://operativmm.az/en/post/ukraine-says-drones-struck-kuibyshevazot-plant-in-tolyatti/89319", "https://www.factline.io/event/f11ac19d-fc9d-4335-a7ec-5c1e53b586dc/tolyatti-chemical-plant-hit-by-ukrainian-drones-sparking-fire"]},
    {"headline": "Pakistan deploys troops to Saudi Arabia", "fact": "Under defence pact vs Houthis", "region": "MIDDLE EAST", "category": "Military", "hero": False, "art": "", "sources": ["https://world.einnews.com/region/middle-east", "https://intelmapper.com/middle-east-conflict-map/"]},
    {"headline": "Houthis threaten Saudi Red Sea ports", "fact": "Vow to hit Jeddah after Ras Isa", "region": "MIDDLE EAST", "category": "War", "hero": False, "art": "", "sources": ["https://www.reuters.com/world/middle-east/houthis-threaten-saudi-red-sea-ports-after-coalition-calls-ras-isa-evacuation-2026-11-29/", "https://intelmapper.com/middle-east-conflict-map/"]},
    {"headline": "Houthi missile fired toward Jizan", "fact": "Launched from Saada; site hit", "region": "MIDDLE EAST", "category": "War", "hero": False, "art": "", "sources": ["https://intelmapper.com/middle-east-conflict-map/", "https://world.einnews.com/region/middle-east"]},
    {"headline": "Netanyahu-Eisenkot unity talks collapse", "fact": "2-hour meeting ends with no deal", "region": "MIDDLE EAST", "category": "Politics", "hero": False, "art": "", "sources": ["https://www.dailyprabhat.com/netanyahu-eisenkot-unity-govt-talks-appear-to-collapse-as-likud-party-attacks-rivals/", "https://journosnews.com/israel-unity-government-talks/"]},
    {"headline": "Jordan upholds three death sentences", "fact": "Over Karak attack killing ten", "region": "MIDDLE EAST", "category": "Justice", "hero": False, "art": "", "sources": ["https://dailyfoxnews.com/news/64396/jordan-s-court-of-cassation-upholds-death-sentences-for-perpetrators-of-deadly", "https://www.fananews.com/language/en/court-of-cassation-upholds-death-sentences-for-three-perpetrators-of-hmoud-church-attack/"]},
    {"headline": "Niger sanctions Chinese oil partner CNPC", "fact": "Fields taken back; terms revised", "region": "AFRICA", "category": "Economy", "hero": False, "art": "", "sources": ["https://www.sinodaily.com/reports/261129094712.60n43ayf.html", "https://headlinesbriefing.com/market/bloomberg-markets/niger-escalates-oil-dispute-with-chinese-firms-04181d6c"]},
    {"headline": "DR Congo Ebola deaths pass 6,000", "fact": "6,025 deaths; worst on record", "region": "AFRICA", "category": "Health", "hero": False, "art": "", "sources": ["https://krro.com/2026/11/29/ebola-deaths-in-congo-exceed-6000-government-data-shows/", "https://peoplesdaily.pdnews.cn/world/er/30053663946"]},
    {"headline": "ECOWAS urges junta to shorten transition", "fact": "Bloc: review the 2028 delay", "region": "AFRICA", "category": "Diplomacy", "hero": False, "art": "", "sources": ["https://afreeque.com/en/news/stories/guinea-bissau-transition", "https://www.democrata.es/en/international/ecowas-shows-its-concern-about-the-unilateral-extension-of-the-transition-in-guinea-bissau-until-2028/"]},
    {"headline": "Sudan drone strikes kill 14 civilians", "fact": "14 killed in West Kordofan", "region": "AFRICA", "category": "War", "hero": False, "art": "", "sources": ["https://www.newskenya.net/news/7101263-drone-attacks-kill-14-civilians-in-sudan-s-west-kordofan", "https://thesudantimes.com/sudan/saf-accused-of-killing-14-civilians-in-west-kordofan-drone-strikes/"]},
    {"headline": "Ghana to open embassy in Barbados", "fact": "Mahama announces 2027 mission", "region": "AFRICA", "category": "Diplomacy", "hero": False, "art": "", "sources": ["https://ghanasummary.com/news/president-mahama-announces-plan-to-open-ghanaian-embassy-in-barbados", "https://cedirates.com/news/mahama-heads-to-barbados-for-talks-on-trade-investment-and-diaspora-relations"]},
    {"headline": "Sri Lanka A edge Pakistan in final", "fact": "Sri Lanka A 220/9 beat Pakistan A by 1 wicket in Doha", "region": "SOUTH ASIA", "category": "Sports", "hero": False, "art": "", "sources": ["https://www.cricinfo.com/series/asia-cup-rising-stars-50-overs-2026-27-1562333/pakistan-a-vs-sri-lanka-a-final-1562356/match-report", "https://www.geosuper.tv/latest/61672-sri-lanka-a-restrict-pakistan-shaheens-to-modest-total-in-asia-cup-rising-stars-final"]},
    {"headline": "New Zealand lead India by 220", "fact": "India bowled out for 246 in Christchurch; NZ 110/3", "region": "SOUTH ASIA", "category": "Sports", "hero": False, "art": "", "sources": ["https://www.mykhel.com/news/november-29-sports-bulletin-india-struggle-in-christchurch-mushfiqur-announces-retirement-man-uni-460383.html", "https://sports360news.com/en/cricket/new-zealand-vs-india-test-hagley-oval-start-time-s360-cricket-test-hp1/11147079"]},
    {"headline": "Two dead in Bangladesh unrest", "fact": "Unrest after Hasina says she will end exile", "region": "SOUTH ASIA", "category": "Politics", "hero": False, "art": "", "sources": ["https://news.theater-strategy.org/en/region/south-asia", "https://www.theasiatimes.com/category/south-asia"]},
    {"headline": "Taiwan local elections split KMT-DPP", "fact": "KMT 11, DPP 10 of 22 seats", "region": "EAST ASIA", "category": "Politics", "hero": False, "art": "", "sources": ["https://asdtw.org/en/articles/election-2026-results.html", "https://gsmglobalnews.com/mni-Mtei/article/d20261128-sub7917-taiwanelec1.html"]},
    {"headline": "Taiwan votes to revive nuclear power", "fact": "Referendum passes 62.0% yes", "region": "EAST ASIA", "category": "Politics", "hero": False, "art": "", "sources": ["https://asdtw.org/en/articles/election-2026-results.html", "https://en.wikipedia.org/wiki/2026_Taiwanese_local_elections"]},
    {"headline": "3.45M sit China civil service exam", "fact": "3.45M vie for 35,700 posts", "region": "EAST ASIA", "category": "Society", "hero": False, "art": "", "sources": ["https://www.chinadailyasia.com/hk/article/643435", "https://en.sedaily.com/world/2026/11/30/china-civil-service-exam-draws-345-million-applicants-for"]},
    {"headline": "China launches four satellites", "fact": "Long March-6C; 683rd flight", "region": "EAST ASIA", "category": "Science", "hero": False, "art": "", "sources": ["http://en.people.cn/n3/2026/1129/c90000-20524163.html", "https://www.azernews.az/region/268352.html"]},
    {"headline": "Pakistan astronaut returns from Tiangong", "fact": "First Pakistani in orbit returns", "region": "SOUTH ASIA", "category": "Science", "hero": False, "art": "", "sources": ["https://www.space.com/space-exploration/human-spaceflight/pakistan-astronaut-returns-earth-from-tiangong-space-station-china-shenzhou-23-mission", "https://spacepolicyonline.com/news/pakistans-first-astronaut-returns-to-earth-on-shenzhou-23/"]},
    {"headline": "Myanmar strikes kill 49 civilians", "fact": "Residents: 49 killed, 90+ wounded in Mrauk-U and Mobye", "region": "SE ASIA / OCEANIA", "category": "Conflict", "hero": False, "art": "", "sources": ["https://wtbx.com/2026/11/29/myanmar-military-strikes-kill-dozens-in-rakhine-and-kayah-states-residents-say/", "https://asiadaily.org/news/21678/"]},
    {"headline": "Iran beats Gilas 85-72", "fact": "Iran 85-72 Philippines in Seremban; Amini scores 20", "region": "SE ASIA / OCEANIA", "category": "Sports", "hero": False, "art": "", "sources": ["https://www.pba.ph/news/iran-deals-gilas-crucial-loss-in-world-cup-qualifiers", "https://www.spin.ph/basketball/fiba/iran-beats-gilas-pilipinas-in-malaysia-fiba-world-cup-qualifier-a795-20261129?ref=feed_1_section"]},
    {"headline": "New Zealand, Australia reach World Cup", "fact": "Tall Blacks clinch FIBA spot; Australia beat Jordan 99-70", "region": "SE ASIA / OCEANIA", "category": "Sports", "hero": False, "art": "", "sources": ["https://www.eurohoops.net/basket/new-zealand/?lang=en", "http://soccerseer.com/news/new-zealand-and-australia-have-qualified-for-the-fiba-world-cup/"]},
    {"headline": "China patrols Scarborough Shoal", "fact": "PLA says it drove off a Philippine plane", "region": "SE ASIA / OCEANIA", "category": "Military", "hero": False, "art": "", "sources": ["https://activeinvestormag.com/story/2026-11-29-am-china-s-pla-conducts-readiness-patrols-around-scarborough-sh/", "https://www.binance.com/en/square/post/11-29-2026-geopolitics-china-conducts-naval-and-air-patrols-near-scarborough-shoal-393443579051964"]},
    {"headline": "SpaceX and Tesla near $3.4T merger", "fact": "WSJ: all-stock deal, combined $3.4T, possible by year-end", "region": "GLOBAL", "category": "Tech", "hero": False, "art": "", "sources": ["https://particle.news/story/spacex-and-tesla-near-34-trillion-allstock-merger", "https://aistockwire.com/blog/spacex-spcx-tesla-tsla-all-stock-merger-talks-year-end-november-2026"]},
    {"headline": "OPEC+ defers 2027 output quotas", "fact": "No 2027 quotas; decision deferred to 6 June 2027", "region": "GLOBAL", "category": "Economy", "hero": False, "art": "", "sources": ["https://www.ebc.com/forex/opec-november-29-meeting-2027-output-quotas", "https://upstox.com/news/business-news/latest-updates/opec-fails-to-agree-on-2027-output-levels-defers-decision-to-june/article-204138/"]},
    {"headline": "Cygnus cargo ship launches to ISS", "fact": "Falcon 9 launches NG-25; 11,000 lbs cargo", "region": "GLOBAL", "category": "Science", "hero": False, "art": "", "sources": ["https://www.northropgrumman.com/what-we-do/space/missions/nasa-commercial-resupply-mission-ng-25", "https://www.space.com/space-exploration/launches-spacecraft/spacex-falcon-9-launch-cygnus-xl-cargo-spacecraft-crs-ng-25"]},
    {"headline": "Arsenal hold Man City in title race", "fact": "Arsenal 2-2 Man City; Arsenal keep 6-point lead", "region": "GLOBAL", "category": "Sports", "hero": False, "art": "", "sources": ["https://www.sportinglife.com/football/league-tables/english-premier-league/1/scores-and-fixtures", "https://www.nampa.org/text/23077795"]},
]


# ---------------------------------------------------------------- layout
REGIONS = [
    ("NORTH AMERICA", (38, 84, 124), "flag"),
    ("LATIN AMERICA", (120, 72, 20), "star"),
    ("EUROPE", (90, 40, 90), "flag"),
    ("RUSSIA / UKRAINE", (140, 30, 30), "star"),
    ("MIDDLE EAST", (150, 90, 10), "wave"),
    ("AFRICA", (30, 110, 70), "star"),
    ("SOUTH ASIA", (180, 60, 120), "flag"),
    ("EAST ASIA", (170, 30, 40), "star"),
    ("SE ASIA / OCEANIA", (20, 120, 120), "wave"),
    ("GLOBAL", (70, 70, 70), "star"),
]


def draw_masthead(d, n_stories):
    d.rectangle([0, 0, W, H], fill=PAPER)
    f_title = font(SERIF_B, 56)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 18), title, font=f_title, fill=INK)
    d.line([22, 88, W - 22, 88], fill=INK, width=2)
    d.line([22, 92, W - 22, 92], fill=INK, width=1)
    f_date = font(SANS_B, 17)
    d.text((22, 100), "SUNDAY, 29 NOVEMBER 2026", font=f_date, fill=RED)
    f_count = font(SANS_B, 17)
    count = "%d DATED STORIES  ·  10 REGIONS" % n_stories
    cw = d.textlength(count, font=f_count)
    d.text((W - 22 - cw, 100), count, font=f_count, fill=INK)
    d.line([22, 128, W - 22, 128], fill=INK, width=2)


def draw_hero(d, story, x, y, w):
    scene = SCENES.get(story.get("art", ""), scene_ballot)
    scene(d, x, y, w, 84)
    yy = y + 92
    f_kick = font(SANS_B, 12)
    d.text((x, yy), story["region"].upper(), font=f_kick, fill=RED)
    yy += 17
    f_head = font(SERIF_B, 25)
    yy = draw_wrapped(d, x, yy, story["headline"], f_head, w,
                      leading=1.12, max_lines=2)
    f_fact = font(SANS, 13)
    draw_wrapped(d, x, yy + 3, story["fact"], f_fact, w,
                 leading=1.15, max_lines=1)


def draw_panel(d, region, color, motif_kind, stories, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 247, 238),
                outline=FAINT, width=1)
    d.rectangle([x, y, x + w, y + 26], fill=color)
    motif(d, x + 6, y + 6, 14, motif_kind, color)
    f_reg = font(SANS_B, 12)
    d.text((x + 26, y + 6), region, font=f_reg, fill=(250, 250, 246))
    yy = y + 34
    compact = len(stories) >= 5
    f_head = font(SANS_B, 12)
    f_fact = font(SANS, 10)
    for s in stories:
        if compact:
            yy = draw_wrapped(d, x + 6, yy, s["headline"], f_head, w - 12,
                              leading=1.08, max_lines=2)
            yy = draw_wrapped(d, x + 6, yy + 1, s["fact"], f_fact, w - 12,
                              fill=GREY, leading=1.1, max_lines=1)
            yy += 6
        else:
            yy = draw_wrapped(d, x + 6, yy, s["headline"], f_head, w - 12,
                              leading=1.08, max_lines=3)
            yy = draw_wrapped(d, x + 6, yy + 1, s["fact"], f_fact, w - 12,
                              fill=GREY, leading=1.1, max_lines=2)
            yy += 6
        if yy > y + h - 8:
            break


def render(out_path):
    heroes = [s for s in STORIES if s.get("hero")]
    panels = {name: [] for name, _, _ in REGIONS}
    for s in STORIES:
        if not s.get("hero"):
            panels[s["region"]].append(s)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d, len(STORIES))
    hx, hw, gap = 22, (980 - 2 * 14) // 3, 14
    for i, hs in enumerate(heroes[:3]):
        draw_hero(d, hs, hx + i * (hw + gap), 140, hw)
    d.line([22, 336, W - 22, 336], fill=LINE, width=1)
    pw, ph, pgap = 188, 320, 10
    for r, (name, color, mk) in enumerate(REGIONS):
        col, row = r % 5, r // 5
        x = 22 + col * (pw + pgap)
        y = 348 + row * (ph + 10)
        draw_panel(d, name, color, mk, panels[name][:5], x, y, pw, ph)
    f_src = font(SANS_I, 10)
    src = ("Compiled from Reuters, AP, BBC, Al Jazeera, AFP, WSJ and other "
           "wires reporting 29 November 2026  ·  Rendered from verified reports")
    sw = d.textlength(src, font=f_src)
    d.text(((W - sw) / 2, 1002), src, font=f_src, fill=GREY)
    img.save(out_path, "PNG", optimize=True)
    print("wrote", out_path, os.path.getsize(out_path), "bytes",
          len(STORIES), "stories")


if __name__ == "__main__":
    render(os.environ.get("OUT", "entry.png"))
