#!/usr/bin/env python3
"""Build the STR Booster demo templates, one per agency type.

Each type shares the approved v3 layout (Linda's Beach, Dec 1 2026) and
changes palette, fonts, hero art, wording and section content.
Usage: python3 build.py            -> writes <type>.html next to this file
To make a prospect demo: copy the matching <type>.html to demos/<prospect>/index.html
and replace every sample name, photo slot (class "m") and the hero video.
"""
import html, pathlib

HERE = pathlib.Path(__file__).parent

# Inline SVG skylines used as the hero art until real video/photos are added.
SIL = {
 "coastal": '<path d="M0 520 C200 500 380 540 600 515 S1000 500 1200 520 L1200 700 L0 700Z" fill="rgba(255,255,255,.18)"/><path d="M0 560 C240 545 420 575 640 555 S1020 545 1200 560 L1200 700 L0 700Z" fill="rgba(255,255,255,.22)"/>',
 "mountain": '<path d="M0 520 L160 380 L260 450 L420 250 L560 420 L690 330 L860 470 L1000 300 L1200 470 L1200 700 L0 700Z" fill="rgba(255,255,255,.10)"/><path d="M0 600 L180 480 L300 540 L470 410 L640 560 L820 450 L980 560 L1200 480 L1200 700 L0 700Z" fill="rgba(0,0,0,.25)"/><path d="M420 250 L470 300 L455 296 L440 310 L420 290 L400 312 L388 296 L372 300Z" fill="rgba(255,255,255,.35)"/>',
 "lakeside": '<path d="M0 470 C150 420 300 430 450 450 S760 400 900 430 S1100 440 1200 420 L1200 520 L0 520Z" fill="rgba(0,0,0,.18)"/><rect y="520" width="1200" height="180" fill="rgba(255,255,255,.12)"/><path d="M0 540 L1200 540" stroke="rgba(255,255,255,.25)" stroke-width="2"/>',
 "city": '<path d="M0 700 L0 470 L70 470 L70 410 L130 410 L130 480 L190 480 L190 360 L215 330 L240 360 L240 480 L300 480 L300 430 L380 430 L380 500 L440 500 L440 300 L470 260 L500 300 L500 500 L560 500 L560 420 L640 420 L640 470 L700 470 L700 380 L760 380 L760 490 L830 490 L830 340 L860 340 L860 460 L930 460 L930 400 L1010 400 L1010 480 L1080 480 L1080 430 L1200 430 L1200 700Z" fill="rgba(0,0,0,.22)"/>',
}

TYPES = {
 # ---------------------------------------------------------------- coastal
 "coastal": dict(
   based_on="Constance Hotels (bright, airy, island light)",
   fonts="Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,300;1,400&family=Jost:wght@300;400;500",
   serif='"Cormorant Garamond",Georgia,serif', sans='"Jost",system-ui,sans-serif',
   paper="#f6f3ee", paper2="#ece6dc", ink="#1d1f1e", onink="#fff", soft="#6b6a65", accent="#23404b", onaccent="#fff",
   ph=("#b9cdd4","#e7dccb"), hero=("#7fa7b6","#d8ccb8"), htrans="none", logo_track=".18em",
   brand="Harbour &amp; Dune", place="Outer Banks", tel="252 555 0142",
   eyebrow="Oceanfront cottages &amp; village homes", h1="Ten steps", h1em="from the sand.",
   video_hint="aerial beach, waves on sand, morning light",
   unit_label="Home", units=["Any home","Oceanfront cottage","Village home","The whole compound"],
   intro=("Welcome","Your second home<br>on the Outer Banks.","Five cottages on the dunes. Eight homes in the village. Soft colours, crisp linens and one host who always answers the phone."),
   homes=("On the beach","The cottages",[("The Dune House","1926 bungalow · 7 bedrooms · sleeps 21"),("Seaside 1","6 bedrooms · sleeps 19"),("Seaside 2","2 bedrooms · sleeps 7"),("Seaside 3","2 bedrooms · sleeps 6"),("Seaside 4","For two · rated 9.8 / 10")]),
   band=("Inside","Soft blues.","White beadboard."),
   amen=["Beach chairs &amp; umbrellas","Outdoor shower","Grill on the deck","Steps to the sand"],
   slider=("In the village","Village homes",[("Main Street","Harbour View"),("Main Street","Sea Oats"),("Main Street","The Lighthouse"),("Main Street","Garden Cottage"),("Pier Road","Pier House"),("Pier Road","Driftwood"),("Sound Side","Sunset Loft"),("Sound Side","Heron Cottage")]),
   moments=("The Outer Banks","A day at Harbour &amp; Dune",[("Mornings","Coffee on the porch, then straight onto the sand. No car, no parking, no crowds."),("Days","Walk to the pier and the village. The lighthouse is a short ride away."),("Evenings","Grill on the deck, then watch the sun go down over the sound.")]),
   quote=("9.8 / 10 · 147 reviews","“I loved the cottage right next to the ocean.”","A guest · August"),
   perks=[("No booking fees","Direct only"),("Talk to your host","252 555 0142"),("Weddings &amp; reunions","Whole compound")],
 ),
 # --------------------------------------------------------------- mountain
 "mountain": dict(
   based_on="The Brecon, Adelboden (dark alpine, warm wood, fireplace glow)",
   fonts="Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;1,9..144,300&family=Manrope:wght@300;400;500",
   serif='"Fraunces",Georgia,serif', sans='"Manrope",system-ui,sans-serif',
   paper="#1c1f1c", paper2="#242823", ink="#ece6da", onink="#1c1f1c", soft="#a59f92", accent="#8a5a35", onaccent="#fff",
   ph=("#3b4438","#7a6a55"), hero=("#2f3a35","#6d7a7e"), htrans="none", logo_track=".22em",
   brand="Pine Hollow", place="Blue Ridge Mountains", tel="828 555 0187",
   eyebrow="Cabins in the Blue Ridge", h1="Above the clouds,", h1em="by the fire.",
   video_hint="misty mountain ridge, forest drone, snow on pines",
   unit_label="Cabin", units=["Any cabin","Ridge-top cabins","Creekside cabins","The lodge (groups)"],
   intro=("Welcome","Slow mornings.<br>Long views.","Six hand-built cabins on forty wooded acres. Hot tubs on every deck, stone fireplaces and fresh firewood waiting when you arrive."),
   homes=("On the ridge","The cabins",[("The Lodge","5 bedrooms · sleeps 14 · game room"),("Hawk's Rest","3 bedrooms · hot tub · long-range view"),("Laurel","2 bedrooms · sleeps 6"),("Fern Creek","Creekside · sleeps 4"),("The Hideaway","For two · rated 4.98")]),
   band=("Inside","Stone, timber","and a crackling fire."),
   amen=["Hot tub on every deck","Wood-burning fireplace","Ski &amp; bike storage","Dogs welcome"],
   slider=("By the water","Creekside cabins",[("Creekside","River Birch"),("Creekside","Trout Run"),("Creekside","Mossy Stone"),("Creekside","Old Mill"),("Valley","Meadow View"),("Valley","Apple Barn"),("Valley","Hayloft"),("Valley","Firefly")]),
   moments=("The Blue Ridge","Every season at Pine Hollow",[("Winter","Ski in the morning, hot tub under the stars, chili on the stove."),("Summer","Waterfall hikes, tubing on the river and dinner on the porch."),("Autumn","The ridge turns gold and red. Book early; the leaves sell out.")]),
   quote=("4.98 ★ · 312 reviews","“We watched the sunrise from the hot tub. Already booked next winter.”","A guest · January"),
   perks=[("No booking fees","Direct only"),("Firewood included","Every stay"),("Groups &amp; retreats","Book the whole hollow")],
 ),
 # --------------------------------------------------------------- lakeside
 "lakeside": dict(
   based_on="Castello del Sole, Ascona (lake estate, gardens, vineyard calm)",
   fonts="EB+Garamond:ital,wght@0,400;0,500;1,400&family=Karla:wght@300;400;500",
   serif='"EB Garamond",Georgia,serif', sans='"Karla",system-ui,sans-serif',
   paper="#f4f1e8", paper2="#e7e5d6", ink="#26291f", onink="#fff", soft="#6c6e5f", accent="#4d5a3a", onaccent="#fff",
   ph=("#a9b48e","#e5d6b8"), hero=("#7d8f6a","#c9b48d"), htrans="none", logo_track=".2em",
   brand="Larkspur", place="Finger Lakes", tel="607 555 0119",
   eyebrow="Lake houses &amp; vineyard cottages", h1="Where the lake", h1em="meets the vines.",
   video_hint="calm lake at sunrise, dock, vineyard rows",
   unit_label="House", units=["Any house","On the lake","In the vineyard","The whole estate"],
   intro=("Welcome","A quiet estate<br>on the water.","Four lake houses with their own docks and three cottages among the vines. Kayaks, a fire pit and a bottle from the neighbours on arrival."),
   homes=("On the water","The lake houses",[("The Boathouse","4 bedrooms · private dock · sleeps 10"),("Willow","3 bedrooms · sleeps 8"),("Heron Point","2 bedrooms · sleeps 5"),("The Landing","2 bedrooms · sleeps 4"),("Lark Cottage","For two · rated 4.97")]),
   band=("Outside","Long tables,","golden evenings."),
   amen=["Private dock","Kayaks &amp; paddleboards","Fire pit","Wineries within walking distance"],
   slider=("Among the vines","Vineyard cottages",[("Vineyard","Riesling"),("Vineyard","Cabernet Franc"),("Vineyard","The Press House"),("Orchard","Orchard Cottage"),("Orchard","The Granary"),("Hillside","Lookout"),("Hillside","Stone Barn"),("Hillside","Meadow")]),
   moments=("The Finger Lakes","A day at Larkspur",[("On the water","Coffee on the dock, a morning paddle and a swim before lunch."),("In the hills","Tastings at twenty wineries and waterfall walks in the gorges."),("At the table","Farm-stand dinners by the fire pit as the lake goes pink.")]),
   quote=("4.97 ★ · 204 reviews","“The most peaceful week we’ve had in years.”","A guest · September"),
   perks=[("No booking fees","Direct only"),("Welcome bottle","From the vineyard"),("Weddings &amp; retreats","The whole estate")],
 ),
 # ------------------------------------------------------------------- city
 "city": dict(
   based_on="Grand Hotel Miramare (classic grand hotel, deep tones, brass details)",
   fonts="Playfair+Display:ital,wght@0,400;0,500;1,400&family=Montserrat:wght@300;400;500",
   serif='"Playfair Display",Georgia,serif', sans='"Montserrat",system-ui,sans-serif',
   paper="#f5f1ea", paper2="#ebe3d6", ink="#1f1a1d", onink="#fff", soft="#6e6466", accent="#4a1f2b", onaccent="#f3e6c8",
   ph=("#b49a86","#e8dccb"), hero=("#4a3a3f","#a48e78"), htrans="none", logo_track=".24em",
   brand="The Sterling", place="Charleston", tel="843 555 0163",
   eyebrow="Historic townhouses &amp; city apartments", h1="Live like a local", h1em="in the old city.",
   video_hint="historic street at golden hour, city rooftops, cobblestones",
   unit_label="Residence", units=["Any residence","Historic townhouses","City apartments","Whole building (groups)"],
   intro=("Welcome","Your own address<br>in Charleston.","Restored 19th-century townhouses and light-filled apartments, all within a ten-minute walk of King Street. Self check-in, real kitchens, local tips."),
   homes=("In the historic district","The townhouses",[("The Sterling House","1852 · 4 bedrooms · private garden"),("Queen Street","3 bedrooms · piazza porch"),("Rainbow Row","2 bedrooms · sleeps 5"),("The Carriage House","1 bedroom · courtyard"),("Church Street","For two · rated 4.96")]),
   band=("Inside","High ceilings,","heart pine floors."),
   amen=["Walk to 100+ restaurants","Self check-in","Off-street parking","Fast Wi-Fi &amp; desk"],
   slider=("Around town","City apartments",[("King Street","King Loft"),("King Street","The Mercantile"),("French Quarter","Bay Street Flat"),("French Quarter","The Cotton Exchange"),("Harleston","Ansonborough"),("Harleston","Garden Flat"),("Waterfront","Harbour View"),("Waterfront","The Battery")]),
   moments=("Charleston","A day at The Sterling",[("Mornings","Biscuits around the corner, then a walk along the Battery."),("Afternoons","Galleries, King Street shops and a carriage ride through the old city."),("Evenings","Rooftop drinks and dinner at the chef’s counter, all on foot.")]),
   quote=("4.96 ★ · 389 reviews","“Better than any hotel we’ve stayed in, and right where we wanted to be.”","A guest · April"),
   perks=[("No booking fees","Direct only"),("Local concierge","Text us anytime"),("Long stays","Weekly &amp; monthly rates")],
 ),
}

CSS = r"""
:root{--paper:%(paper)s;--paper-2:%(paper2)s;--ink:%(ink)s;--on-ink:%(onink)s;--soft:%(soft)s;--accent:%(accent)s;--on-accent:%(onaccent)s;
--line:color-mix(in srgb,var(--ink) 15%%,transparent);--ph1:%(ph1)s;--ph2:%(ph2)s;--serif:%(serif)s;--sans:%(sans)s}
*{box-sizing:border-box;margin:0;padding:0}html{scroll-behavior:smooth}
body{font-family:var(--sans);font-weight:300;color:var(--ink);background:var(--paper);line-height:1.7;-webkit-font-smoothing:antialiased}
img{display:block;max-width:100%%}a{color:inherit;text-decoration:none}
.wrap{width:min(1320px,100%% - 48px);margin-inline:auto}
.eyebrow{font-size:.72rem;letter-spacing:.32em;text-transform:uppercase;font-weight:400}
h1,h2,h3{font-family:var(--serif);font-weight:300;line-height:1.05;letter-spacing:-.005em;text-transform:%(htrans)s}
.more{display:inline-flex;align-items:center;gap:14px;font-size:.72rem;letter-spacing:.28em;text-transform:uppercase;font-weight:400}
.more::after{content:"";width:42px;height:1px;background:currentColor;transition:width .4s}.more:hover::after{width:70px}
.m{position:relative;overflow:hidden;background:linear-gradient(150deg,var(--ph1),var(--ph2))}
.m img{width:100%%;height:100%%;object-fit:cover;transition:transform 1.6s cubic-bezier(.2,.7,.2,1)}a:hover .m img{transform:scale(1.04)}
.m span{position:absolute;inset:0;display:grid;place-items:center;font-family:var(--serif);font-style:italic;font-size:1.4rem;color:rgba(255,255,255,.75);text-align:center;padding:12px}
header{position:fixed;inset:0 0 auto 0;z-index:40;color:#fff;transition:background .4s,color .4s,border-color .4s;border-bottom:1px solid transparent}
header .wrap{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;height:92px}
header.solid{background:var(--paper);color:var(--ink);border-color:var(--line)}
.menu-btn{justify-self:start;background:none;border:0;color:inherit;font:400 .72rem var(--sans);letter-spacing:.32em;text-transform:uppercase;display:flex;align-items:center;gap:14px;cursor:pointer}
.menu-btn i{display:block;width:26px;height:1px;background:currentColor;position:relative}
.menu-btn i::after{content:"";position:absolute;left:0;top:7px;width:18px;height:1px;background:currentColor}
.logo{text-align:center;line-height:1;display:block}
.logo b{display:block;font-family:var(--serif);font-weight:400;font-size:1.9rem;letter-spacing:%(track)s;text-transform:uppercase}
.logo small{display:block;font-size:.6rem;letter-spacing:.42em;text-transform:uppercase;margin-top:6px;opacity:.85}
.hdr-right{justify-self:end;display:flex;align-items:center;gap:26px}.hdr-right .tel{font-size:.78rem;letter-spacing:.12em}
.book-btn{border:1px solid currentColor;padding:12px 26px;font-size:.72rem;letter-spacing:.32em;text-transform:uppercase;font-weight:400;transition:background .3s,color .3s}
header:not(.solid) .book-btn:hover{background:#fff;color:#111}
header.solid .book-btn{background:var(--ink);color:var(--on-ink);border-color:var(--ink)}
.overlay{position:fixed;inset:0;z-index:60;background:var(--accent);color:var(--on-accent);display:grid;grid-template-columns:1fr 1fr;opacity:0;pointer-events:none;transition:opacity .5s}
.overlay.open{opacity:1;pointer-events:auto}
.overlay nav{padding:140px 8vw;display:flex;flex-direction:column;gap:10px}
.overlay nav a{font-family:var(--serif);font-size:clamp(2rem,4vw,3.4rem);font-weight:300;opacity:.9}.overlay nav a:hover{opacity:1;font-style:italic}
.overlay .m{height:100%%}
.overlay .close{position:absolute;top:34px;left:24px;background:none;border:0;color:inherit;font:400 .72rem var(--sans);letter-spacing:.32em;text-transform:uppercase;cursor:pointer}
.overlay .info{position:absolute;left:8vw;bottom:48px;font-size:.85rem;opacity:.8}
.hero{position:relative;height:100svh;min-height:620px;color:#fff;overflow:hidden;padding:0;background:linear-gradient(170deg,%(hero1)s,%(hero2)s)}
.hero svg{position:absolute;inset:auto 0 0 0;width:100%%;height:100%%}
.hero video{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,14,16,.38),rgba(10,14,16,.06) 35%%,rgba(10,14,16,.12) 60%%,rgba(10,14,16,.55))}
.hero-copy{position:absolute;z-index:2;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 24px 80px}
.hero h1{font-size:clamp(3.2rem,8vw,7.6rem);font-weight:300;margin-top:22px}.hero h1 em{font-style:italic}
.concept{position:absolute;z-index:3;top:104px;left:50%%;transform:translateX(-50%%);font-size:.62rem;letter-spacing:.24em;text-transform:uppercase;background:rgba(0,0,0,.35);padding:7px 14px;white-space:nowrap}
.bbar{position:absolute;z-index:3;left:50%%;bottom:0;transform:translateX(-50%%);width:min(1100px,100%% - 48px);display:grid;grid-template-columns:1.5fr 1fr 1.2fr auto;background:var(--paper);color:var(--ink)}
.bbar label{display:flex;flex-direction:column;justify-content:center;padding:20px 28px;border-right:1px solid var(--line);font-size:.64rem;letter-spacing:.3em;text-transform:uppercase;color:var(--soft);font-weight:400}
.bbar .dates{display:flex;gap:10px;align-items:center;color:var(--ink)}
.bbar input,.bbar select{border:0;background:transparent;font:400 1rem var(--sans);color:var(--ink);padding-top:6px;outline:none;letter-spacing:.02em;text-transform:none;width:100%%;color-scheme:%(scheme)s}
.bbar select option{background:var(--paper);color:var(--ink)}
.bbar .dates input{width:auto;max-width:150px}
.bbar button{background:var(--ink);color:var(--on-ink);border:0;padding:0 46px;font:400 .74rem var(--sans);letter-spacing:.34em;text-transform:uppercase;cursor:pointer;transition:background .3s,color .3s}
.bbar button:hover{background:var(--accent);color:var(--on-accent)}
section{padding:150px 0}
.intro{text-align:center;max-width:760px;margin:0 auto}.intro h2{font-size:clamp(2.4rem,4.6vw,4rem);margin:26px 0}.intro p{font-size:1.08rem;color:var(--soft)}
.split{display:grid;grid-template-columns:1fr 1fr;gap:7vw;align-items:center}.split>*{min-width:0}
.split h2{font-size:clamp(2.2rem,3.8vw,3.4rem);margin:22px 0}
.homes-head,.slider-head{display:flex;justify-content:space-between;align-items:end;gap:30px}
.homes-head{margin-bottom:70px}.slider-head{margin-bottom:50px}
.homes-head h2{font-size:clamp(2.4rem,4.6vw,4rem);margin-top:18px}.slider-head h2{font-size:clamp(2.2rem,3.8vw,3.4rem);margin-top:18px}
.homes{display:grid;grid-template-columns:repeat(12,1fr);gap:28px;row-gap:90px}
.home:nth-child(1){grid-column:1 / span 7}.home:nth-child(2){grid-column:9 / span 4;margin-top:140px}
.home:nth-child(3){grid-column:1 / span 4}.home:nth-child(4){grid-column:6 / span 3;margin-top:120px}.home:nth-child(5){grid-column:10 / span 3}
.home .m{aspect-ratio:3/4}.home:nth-child(1) .m{aspect-ratio:4/3}
.num{font-family:var(--serif);font-size:1rem;font-style:italic;color:var(--soft);margin-top:22px}
.home h3{font-size:2rem;margin:4px 0 6px}
.meta{font-size:.7rem;letter-spacing:.24em;text-transform:uppercase;color:var(--soft)}
.amen{border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:0}
.amen ul{list-style:none;display:grid;grid-template-columns:repeat(4,1fr)}
.amen li{padding:34px 24px;text-align:center;font-family:var(--serif);font-size:1.25rem;border-right:1px solid var(--line)}.amen li:last-child{border-right:0}
.band{position:relative;height:92vh;min-height:560px;color:#fff;display:flex;align-items:center;overflow:hidden;padding:0}
.band .m{position:absolute;inset:0}.band .m img{height:116%%}
.band::after{content:"";position:absolute;inset:0;background:rgba(10,14,16,.35)}
.band .copy{position:relative;z-index:2;text-align:center;width:100%%;padding:0 24px}.band h2{font-size:clamp(2.8rem,6vw,5.4rem);margin-top:20px}
.arrows{display:flex;gap:10px}
.arrows button{width:54px;height:54px;border:1px solid var(--line);background:transparent;cursor:pointer;font-size:1.1rem;color:var(--ink);transition:background .3s}
.arrows button:hover{background:var(--ink);color:var(--on-ink)}
.track{display:flex;gap:28px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:max(24px,calc((100vw - 1320px)/2));scrollbar-width:none;padding:0 24px 0 max(24px,calc((100vw - 1320px)/2))}
.track::-webkit-scrollbar{display:none}
.slide{flex:0 0 min(360px,78vw);scroll-snap-align:start}.slide .m{aspect-ratio:3/4}.slide h3{font-size:1.6rem;margin-top:18px}
.moments{background:var(--paper-2)}
.mom-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:70px}
.mom .m{aspect-ratio:4/5}.mom h3{font-size:1.9rem;margin:24px 0 8px}.mom p{color:var(--soft);font-size:.98rem;max-width:34ch}
.quote{text-align:center}
.quote blockquote{font-family:var(--serif);font-weight:300;font-style:italic;font-size:clamp(2rem,4vw,3.4rem);line-height:1.2;max-width:22ch;margin:30px auto 26px}
.quote cite{font-style:normal;font-size:.72rem;letter-spacing:.3em;text-transform:uppercase;color:var(--soft)}
.direct{background:var(--accent);color:var(--on-accent)}.direct p{opacity:.8}
.perks{list-style:none;margin-top:30px;border-top:1px solid rgba(255,255,255,.2)}
.perks li{padding:16px 0;border-bottom:1px solid rgba(255,255,255,.2);font-size:.98rem;display:flex;justify-content:space-between;gap:16px}
.perks li span:last-child{opacity:.7}
form.iq{display:grid;grid-template-columns:1fr 1fr;gap:0 28px}
form.iq label,form.iq input,form.iq select{min-width:0;width:100%%}
form.iq label{display:flex;flex-direction:column;font-size:.64rem;letter-spacing:.3em;text-transform:uppercase;opacity:.9;padding:18px 0;border-bottom:1px solid rgba(255,255,255,.3)}
form.iq .full{grid-column:1/-1}
form.iq input,form.iq select{background:transparent;border:0;color:inherit;font:300 1.05rem var(--sans);padding-top:8px;outline:none;letter-spacing:0;text-transform:none;color-scheme:dark}
form.iq select option{color:#111}
form.iq button{grid-column:1/-1;margin-top:34px;background:var(--on-accent);color:var(--accent);border:0;padding:20px;font:500 .74rem var(--sans);letter-spacing:.34em;text-transform:uppercase;cursor:pointer}
.thanks{display:none;font-family:var(--serif);font-size:1.6rem;font-style:italic}.thanks.show{display:block}
footer{padding:90px 0 50px;font-size:.88rem}
.foot{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:40px;border-bottom:1px solid var(--line);padding-bottom:60px}
.foot .logo{text-align:left}.foot h4{font-size:.68rem;letter-spacing:.3em;text-transform:uppercase;font-weight:400;margin-bottom:16px;color:var(--soft)}
.foot p{line-height:1.9}
.legal{display:flex;justify-content:space-between;gap:20px;padding-top:28px;font-size:.75rem;color:var(--soft);flex-wrap:wrap}
.rv{opacity:0;transform:translateY(30px);transition:opacity 1.1s ease,transform 1.1s cubic-bezier(.2,.7,.2,1)}.rv.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.rv{opacity:1;transform:none;transition:none}.m img{transition:none}html{scroll-behavior:auto}}
@media (max-width:1000px){
 .hdr-right .tel{display:none}.split,.overlay{grid-template-columns:1fr}.overlay .m{display:none}
 .homes{display:flex;flex-direction:column;row-gap:60px}.home{margin-top:0!important}
 .mom-grid{grid-template-columns:1fr;gap:56px}.foot{grid-template-columns:1fr 1fr}
 .amen ul{grid-template-columns:1fr 1fr}.amen li:nth-child(2){border-right:0}.amen li:nth-child(-n+2){border-bottom:1px solid var(--line)}
 .bbar{grid-template-columns:1fr 1fr;width:100%%}.bbar .when{grid-column:1/-1}.bbar button{grid-column:1/-1;padding:20px}
 section{padding:100px 0}}
@media (max-width:640px){
 .wrap{width:min(1320px,100%% - 32px)}header .wrap{grid-template-columns:auto 1fr auto;gap:12px;height:76px}
 .menu-btn span{display:none}.logo b{font-size:1.25rem;letter-spacing:.14em}.logo small{font-size:.5rem;letter-spacing:.32em}
 .book-btn{padding:10px 14px;letter-spacing:.22em}.concept{top:86px;font-size:.55rem;letter-spacing:.16em}
 .hero-copy{padding-bottom:220px}.bbar label{padding:14px 16px}.bbar .dates input{max-width:118px;font-size:.9rem}
 .homes-head,.slider-head{flex-direction:column;align-items:start}.foot{grid-template-columns:1fr}form.iq{grid-template-columns:1fr}
 .amen li{font-size:1.05rem;padding:24px 12px}}
"""

JS = """(function(){
var hdr=document.getElementById('hdr'),menu=document.getElementById('menu');
function onScroll(){hdr.classList.toggle('solid',window.scrollY>window.innerHeight*0.75);}
window.addEventListener('scroll',onScroll,{passive:true});onScroll();
document.getElementById('openMenu').onclick=function(){menu.classList.add('open');menu.setAttribute('aria-hidden','false');};
document.getElementById('closeMenu').onclick=function(){menu.classList.remove('open');menu.setAttribute('aria-hidden','true');};
menu.querySelectorAll('nav a').forEach(function(a){a.onclick=function(){menu.classList.remove('open');};});
var track=document.getElementById('track');
document.querySelectorAll('.arrows button').forEach(function(b){b.onclick=function(){track.scrollBy({left:(+b.dataset.dir)*380,behavior:'smooth'});};});
document.getElementById('iq').addEventListener('submit',function(e){e.preventDefault();this.style.display='none';document.getElementById('thanks').classList.add('show');});
var els=document.querySelectorAll('.rv');
if(!('IntersectionObserver' in window)){els.forEach(function(el){el.classList.add('in');});return;}
var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){en.target.classList.add('in');io.unobserve(en.target);}});},{threshold:.12});
els.forEach(function(el){io.observe(el);});
})();"""


def ph(label):
    # Photo slot. Replace with: <img src="..." alt="..." loading="lazy" onerror="this.remove()">
    return f'<div class="m"><span>{label}</span></div>'


def page(key, t):
    v = dict(t, ph1=t["ph"][0], ph2=t["ph"][1], hero1=t["hero"][0], hero2=t["hero"][1], htrans=t["htrans"],
             track=t["logo_track"], scheme="dark" if key == "mountain" else "light")
    css = CSS % v
    telhref = "tel:+1" + t["tel"].replace(" ", "")
    homes = "\n".join(
        f'<a class="home rv" href="#book">{ph("Photo: " + n)}<p class="num">{i+1:02d}</p><h3>{n}</h3><p class="meta">{m}</p></a>'
        for i, (n, m) in enumerate(t["homes"][2]))
    slides = "\n".join(
        f'<a class="slide" href="#book">{ph(area)}<h3>{n}</h3><p class="meta">{area}</p></a>' for area, n in t["slider"][2])
    moms = "\n".join(f'<div class="mom rv">{ph(h)}<h3>{h}</h3><p>{p}</p></div>' for h, p in t["moments"][2])
    amen = "".join(f"<li>{a}</li>" for a in t["amen"])
    units = "".join(f"<option>{u}</option>" for u in t["units"])
    perks = "".join(f"<li><span>{a}</span><span>{b}</span></li>" for a, b in t["perks"])
    hname = [n for n, _ in t["homes"][2]]
    iqopts = "".join(f"<option>{o}</option>" for o in ["Any that fits"] + hname + t["units"][1:])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<!-- STR Booster demo template: {key}. Based on {t['based_on']}. Built by build.py, do not hand-edit the template itself. -->
<title>{t['brand']} · {t['place']} (concept)</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={t['fonts']}&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<header id="hdr"><div class="wrap">
 <button class="menu-btn" id="openMenu" aria-label="Open menu"><i></i><span>Menu</span></button>
 <a class="logo" href="#"><b>{t['brand']}</b><small>{t['place']}</small></a>
 <div class="hdr-right"><a class="tel" href="{telhref}">{t['tel']}</a><a class="book-btn" href="#book">Book</a></div>
</div></header>
<div class="overlay" id="menu" aria-hidden="true">
 <button class="close" id="closeMenu">Close ✕</button>
 <nav><a href="#homes">{t['homes'][1]}</a><a href="#more">{t['slider'][1]}</a><a href="#moments">{t['moments'][0]}</a><a href="#book">Book direct</a></nav>
 {ph('')}
 <p class="info">{t['tel']}</p>
</div>
<main>
<section class="hero">
 <svg viewBox="0 0 1200 700" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{SIL[key]}</svg>
 <!-- HERO VIDEO: free stock (Mixkit / Pexels), search "{t['video_hint']}". Or the prospect's best photo as poster.
 <video autoplay muted loop playsinline preload="auto" poster="PHOTO.jpg"><source src="VIDEO-1080.mp4" type="video/mp4"><source src="VIDEO-720.mp4" type="video/mp4"></video> -->
 <div class="concept">Concept by STR Booster · not the official site</div>
 <div class="hero-copy"><p class="eyebrow">{t['eyebrow']}</p><h1>{t['h1']} <em>{t['h1em']}</em></h1></div>
 <form class="bbar" onsubmit="event.preventDefault();document.getElementById('book').scrollIntoView();">
  <label class="when">Check in — Check out<span class="dates"><input type="date" aria-label="Check in"> — <input type="date" aria-label="Check out"></span></label>
  <label>Guests<select><option>2 adults</option><option>4 guests</option><option>6 guests</option><option>8 guests</option><option>12+ guests</option></select></label>
  <label>{t['unit_label']}<select>{units}</select></label>
  <button type="submit">Book</button>
 </form>
</section>
<section><div class="wrap intro rv"><p class="eyebrow">{t['intro'][0]}</p><h2>{t['intro'][1]}</h2><p>{t['intro'][2]}</p></div></section>
<section id="homes" style="padding-top:0"><div class="wrap">
 <div class="homes-head rv"><div><p class="eyebrow">{t['homes'][0]}</p><h2>{t['homes'][1]}</h2></div><a class="more" href="#book">Check availability</a></div>
 <div class="homes">
{homes}
 </div>
</div></section>
<section class="amen"><ul class="wrap">{amen}</ul></section>
<section class="band">{ph('')}<div class="copy rv"><p class="eyebrow">{t['band'][0]}</p><h2>{t['band'][1]}<br><em>{t['band'][2]}</em></h2></div></section>
<section id="more">
 <div class="wrap slider-head rv"><div><p class="eyebrow">{t['slider'][0]}</p><h2>{t['slider'][1]}</h2></div>
 <div class="arrows"><button type="button" data-dir="-1" aria-label="Previous">←</button><button type="button" data-dir="1" aria-label="Next">→</button></div></div>
 <div class="track" id="track">
{slides}
 </div>
</section>
<section class="moments" id="moments"><div class="wrap">
 <div class="intro rv"><p class="eyebrow">{t['moments'][0]}</p><h2>{t['moments'][1]}</h2></div>
 <div class="mom-grid">
{moms}
 </div>
</div></section>
<section class="quote"><div class="wrap rv"><p class="eyebrow">{t['quote'][0]}</p><blockquote>{t['quote'][1]}</blockquote><cite>{t['quote'][2]}</cite></div></section>
<section class="direct" id="book"><div class="wrap split">
 <div class="rv"><p class="eyebrow">Book direct</p><h2>Our best rate is always here.</h2><p>Book with us and skip the Airbnb and Vrbo fees.</p><ul class="perks">{perks}</ul></div>
 <div class="rv">
  <form class="iq" id="iq">
   <label>Name<input required></label><label>Email<input type="email" required></label>
   <label>Check in<input type="date"></label><label>Check out<input type="date"></label>
   <label class="full">{t['unit_label']}<select>{iqopts}</select></label>
   <button type="submit">Check availability</button>
  </form>
  <p class="thanks" id="thanks">Thank you. This is a concept page, so nothing was sent.</p>
 </div>
</div></section>
</main>
<footer><div class="wrap">
 <div class="foot">
  <div><a class="logo" href="#"><b style="font-size:1.6rem">{t['brand']}</b><small>{t['place']}</small></a></div>
  <div><h4>Stay</h4><p>{t['homes'][1]}<br>{t['slider'][1]}</p></div>
  <div><h4>Contact</h4><p><a href="{telhref}">{t['tel']}</a></p></div>
 </div>
 <div class="legal"><span>© {t['brand']}</span><span>Concept redesign by STR Booster · details from public listings</span></div>
</div></footer>
<script>{JS}</script>
</body>
</html>
"""


if __name__ == "__main__":
    for k, t in TYPES.items():
        (HERE / f"{k}.html").write_text(page(k, t))
        print("wrote", k)
