#!/usr/bin/env python3
"""Build prospect demo sites from the agency-type templates (build.py).

Each prospect = a template type + overrides (real facts from their public site)
+ a list of their own photo URLs (hotlinked) + a hero photo.
Photo slots are filled in page order: homes, slider, moments, menu, band.
Usage: python3 build_prospects.py [slug ...]  -> writes ../<slug>/index.html
Only use facts and quotes that appear on the prospect's own site. No invented reviews.
"""
import sys, pathlib, html
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build

ROOT = pathlib.Path(__file__).parent.parent

W = "https://wander-upload-assets.wander.com/674400643292594381/files/"
RZ = "https://images.rezfusion.com/evrn/BETVCA/"
BT = "https://www.beartracts.com/sites/default/files/styles/450x350/public/snippets/"
OZ = "https://uc.orez.io/i/"
WA = "https://assets.wander.com/"
SL = "https://gallery.streamlinevrs.com/stl-default-images/2567/home/"
IR = "https://besty-dbs-site-assets.s3.amazonaws.com/tenant-sites/3463-irguest/"

P = {
 # ------------------------------------------------------------ Mountain Escapes
 "mountain-escapes": dict(type="mountain", over=dict(
   brand="Mountain Escapes", place="Blue Ridge · Ocoee River", tel="877 537 2273",
   eyebrow="North Georgia cabins since 2002", h1="Free adventures,", h1em="every day of your stay.",
   unit_label="Cabin", units=["Any cabin", "Blue Ridge", "Ocoee River &amp; Copperhill", "Pet-friendly"],
   intro=("Welcome", "Cabins with<br>the adventure included.",
          "Cabins in Blue Ridge, Blairsville and the Ocoee River area since 2002. Every stay includes complimentary whitewater rafting, ziplining, horseback riding and more."),
   homes=("In the Blue Ridge", "The cabins", [
     ("Golden Mountain Tops", "Suches · 3 bedrooms · hot tub · firepit"),
     ("Dream Catcher", "Blue Ridge · 4 bedrooms · view · pool table"),
     ("No Agenda", "Blue Ridge · 3 bedrooms · game room · pets OK"),
     ("Hawk Haven", "Mineral Bluff · sauna · two fireplaces"),
     ("Altitude Adjustment", "Epworth · 3 bedrooms · rated 5.0")]),
   band=("Inside", "Hot tubs, game rooms", "and a fire going."),
   amen=["Free rafting, zipline &amp; horses", "Hot tubs", "Pet-friendly cabins", "Creekfront &amp; mountain views"],
   slider=("Ocoee River &amp; beyond", "More cabins", [
     ("Copperhill · sleeps 8", "Brew with a View"), ("Copperhill · views", "Rustic Moose Retreat"),
     ("Creekfront hot tub", "Caney Creek Cabin"), ("Historic · walk to dining", "Copper Cottage on Main"),
     ("Morganton · pets OK", "The Deerpath"), ("4 bedrooms · 4.82 ★", "Stoneman Lodge"), ("Sleeps 10 · 5.0 ★", "Songbird Bluff")]),
   moments=("North Georgia", "A day with Mountain Escapes", [
     ("Morning", "Coffee in the hot tub with the ridge in view."),
     ("Afternoon", "Whitewater on the Ocoee, a zipline or a trail ride, included with your stay."),
     ("Evening", "Firepit, game room and stars over the mountains.")]),
   quote=("4.78 ★ · 555 reviews", "“The views are stunning.”", "Meredith · November 2026"),
   perks=[("No booking fees", "Direct only"), ("Free daily adventures", "Rafting, zipline, horses"), ("Talk to a local", "877 537 2273")]),
   hero=WA + "674400550359402739/fullres.webp",
   photos=[W + "abad2ae1-f5c0-45dd-81af-b25de258fd8e.jpeg",
           "https://assets-websites.wander.com/674400643292594381/site-editor/674400643292594381/yqvOB_lWnEOxg8UvAQeWX.jpg",
           W + "7ba629f5-243d-41e8-90ce-1ffb23de2f68.png", W + "f07f318f-f3b5-491c-9b42-974c44165e4f.png",
           W + "d9d2d49c-6d90-445b-9cf3-db09dff764a6.JPG",
           "https://assets-websites.wander.com/674400643292594381/legacy-site-images/cd2268f15b5b066a.jpg",
           WA + "674400550359402739/fullres.webp"]),
 # ------------------------------------------------------------ Bear Tracts
 "bear-tracts": dict(type="mountain", over=dict(
   brand="Bear Tracts", place="Gatlinburg · Smoky Mountains", tel="865 245 2635",
   eyebrow="Smoky Mountain cabin rentals", h1="Find your happy place", h1em="in the Smokies.",
   unit_label="Cabin", units=["Any cabin", "Hot tub", "Pool cabins", "Pet-friendly", "Large groups"],
   intro=("Welcome", "Cabins above<br>Gatlinburg.",
          "Cabins in Gatlinburg, Pigeon Forge, Sevierville and Wears Valley, with contactless check-in and up to $1,072 a day in free attraction passes, Dollywood and Anakeesta included."),
   homes=("Featured", "The cabins", [
     ("Moose Tracks Lodge", "3 bedrooms · 3 baths · sleeps 9"),
     ("Point Of View", "1 bedroom · sleeps 5 · 4.99 ★ (82)"),
     ("Elevated Views", "4 bedrooms · sleeps 12 · 5.0 ★"),
     ("Pool cabins", "Private &amp; shared pools"),
     ("Fire pit cabins", "Evenings outside")]),
   band=("Outside", "Mountain air,", "views from every deck."),
   amen=["Free attraction passes", "Hot tubs &amp; fire pits", "Contactless check-in", "Pet-friendly cabins"],
   slider=("Find your cabin", "Browse by what you love", [
     ("Browse", "Mountain views"), ("Browse", "Resort cabins"), ("Browse", "Indoor pools"), ("Browse", "Fire pits"),
     ("Browse", "Game rooms"), ("Browse", "Pet friendly"), ("Browse", "Large groups"), ("Browse", "Christmas-tree cabins")]),
   moments=("The Smokies", "A day at Bear Tracts", [
     ("Morning", "Coffee on the deck. Guests tell us they see bears almost every day."),
     ("Day", "Dollywood, Anakeesta and the national park, with free passes."),
     ("Evening", "Hot tub and fire pit under the mountain sky.")]),
   quote=("Guest reviews", "“The cabin looked just like the pictures, with beautiful views from the decks!”", "Brenda Olsen"),
   perks=[("No booking fees", "Direct only"), ("Free attraction passes", "Up to $1,072 a day"), ("Talk to us", "865 245 2635")]),
   hero=RZ + "219118/2298370047.jpg?optimize=true&rotate=true&quality=80&width=1800",
   photos=[RZ + "286225/4565080247.jpg?optimize=true&rotate=true&quality=80&width=1000",
           RZ + "219118/2298370047.jpg?optimize=true&rotate=true&quality=80&width=1000",
           RZ + "261399/2600840268.jpg?optimize=true&rotate=true&quality=80&width=1000",
           BT + "2779970986.jpg", BT + "dsc_7943.jpg",
           BT + "dsc_9532.jpg", BT + "snip2_0.jpg", BT + "2779970986.jpg", BT + "dsc_7943.jpg",
           "https://www.beartracts.com/sites/default/files/styles/og_image/public/og_images/wavyleaf-61.jpg"]),
 # ------------------------------------------------------------ Ocean South
 "ocean-south": dict(type="coastal", over=dict(
   brand="Ocean South", place="Orange Beach · Gulf Shores", tel="251 662 9800",
   eyebrow="Gulf-front condos on the Alabama coast", h1="Your balcony", h1em="on the Gulf.",
   unit_label="Condo", units=["Any condo", "Orange Beach", "Gulf Shores", "Destin"],
   intro=("Welcome", "Over 40 condos.<br>One local team.",
          "Gulf-front condos in Orange Beach and Gulf Shores, looked after by Melissa and David Ross. Pools, big balconies and sugar-white sand, booked direct with the people who know every unit."),
   homes=("On the Gulf", "The condos", [
     ("Caribe C504", "Orange Beach · 3 bedrooms · Gulf &amp; bay views"),
     ("Grand Pointe 312", "Huge Gulf-front balcony · 3 bedrooms"),
     ("Breakers 32", "Renovated · 2 bedrooms · Gulf views"),
     ("Island Royale P306", "Gulf Shores · 14th-floor penthouse"),
     ("Enclave 204A", "Destin, Florida · sleeps 8")]),
   band=("Outside", "Sugar-white sand,", "turquoise water."),
   amen=["Gulf-front balconies", "Pools &amp; hot tubs", "Steps to the beach", "Managed by locals"],
   slider=("More on the coast", "More condos", [
     ("2 bedrooms · sleeps 6", "Caribe D516"), ("2 bedrooms · sleeps 6", "Crystal Shores 502"),
     ("2 bedrooms · sleeps 6", "Grand Pointe 203"), ("11 pools · lazy river", "Caribe Resort")]),
   moments=("The Alabama coast", "A day on the Gulf", [
     ("Mornings", "Coffee on the balcony, then down to the sand."),
     ("Days", "Pools, hot tubs and the lazy river at Caribe."),
     ("Evenings", "Sunset over the water from your own balcony.")]),
   quote=("From the Breakers 32 listing", "“Best views in town!”", "Ocean South Properties"),
   perks=[("No booking fees", "Direct only"), ("Talk to Melissa", "251 662 9800"), ("Owners", "Property management")]),
   hero=OZ + "ae166d919cfc44f5a9a30e90075fd95f-LargeOriginal",
   photos=[OZ + "bb071771f1df4e06b8432f60a6d0dfaf-Large", OZ + "14a306ce924046eb97d0c21f17a39267-Large",
           OZ + "40c284158b8e47b2b599a12887606ba7-Large", OZ + "cf94f1beb3314295bb72210c304765de-Large",
           OZ + "6fb9eb0954684036aafd128f8ea94f0c-LargeOriginal",
           OZ + "561d98365121479889600a9a9cee2666-Large", OZ + "ae166d919cfc44f5a9a30e90075fd95f-LargeOriginal",
           OZ + "6fb9eb0954684036aafd128f8ea94f0c-LargeOriginal", OZ + "14a306ce924046eb97d0c21f17a39267-LargeOriginal",
           OZ + "40c284158b8e47b2b599a12887606ba7-LargeOriginal", OZ + "cf94f1beb3314295bb72210c304765de-LargeOriginal",
           OZ + "bb071771f1df4e06b8432f60a6d0dfaf-LargeOriginal"]),
 # ------------------------------------------------------------ Forever Destin
 "forever-destin": dict(type="coastal", over=dict(
   brand="Forever Destin", place="Destin · Miramar Beach", tel="850 396 1802",
   eyebrow="Coastal homes on the Emerald Coast", h1="Your perfect Destin escape", h1em="awaits.",
   unit_label="Home", units=["Any home", "Destin", "Miramar Beach", "Pet-friendly"],
   intro=("Welcome", "Big homes.<br>Every detail handled.",
          "Over 50 coastal homes in Destin and Miramar Beach, with private pools, golf carts and room for the whole family. Book direct, with no middlemen and no platform fees."),
   homes=("Our homes", "The collection", [
     ("Belleza Del Mar", "Destin · 9 bedrooms · heated pool &amp; spa"),
     ("Crystal Playa", "Destin · 7 bedrooms · pool &amp; carriage house"),
     ("All SeaSun", "Miramar Beach · walk to beach · game room"),
     ("Costa Dreams", "Beachfront · 3 bedrooms · chair setup"),
     ("Cobian Pearl", "9 bedrooms · arcade &amp; spa · 5.0 ★")]),
   band=("Outside", "Private pools,", "Gulf views."),
   amen=["Private &amp; heated pools", "Golf carts", "Pet-friendly homes", "Beach chair setups"],
   slider=("More homes", "Something for every group", [
     ("Miramar Beach · sleeps 14", "Waterside Villa"), ("Miramar Beach · golf cart", "Grand Vista Chateau"),
     ("Destin · dog park", "Crystal Beach Dream"), ("Across from the beach", "Seastar Palazzo")]),
   moments=("The Emerald Coast", "A day at Forever Destin", [
     ("Mornings", "Down to the sugar-white sand, chairs already set up."),
     ("Afternoons", "Back to a private pool, or the game room when it rains."),
     ("Evenings", "Gulf views from the balcony and dinner across the street.")]),
   quote=("4.81 ★ · 1,485 reviews", "“Gorgeous home! Everything looked exactly as it did from their photos.”", "A guest · November 2026"),
   perks=[("No platform fees", "Direct only"), ("Winter specials", "Up to 50% off monthly"), ("Talk to us", "850 396 1802")]),
   hero=WA + "683070761073642949/fullres.webp",
   photos=[WA + "683070812252538404/fullres.webp", WA + "683069697779827393/fullres.webp",
           WA + "683070514574396715/fullres.webp", WA + "683070168665948647/fullres.webp",
           WA + "683070761069448644/fullres.webp",
           WA + "683070761061060035/fullres.webp", WA + "683070168686920170/fullres.webp",
           WA + "683069697771438784/fullres.webp", WA + "683070535520749173/fullres.webp",
           WA + "683070168653365733/fullres.webp", WA + "683070514490510621/fullres.webp",
           WA + "683069697767244479/fullres.webp", WA + "683070168649171428/fullres.webp",
           WA + "683070428184317173/fullres.webp", WA + "683069697754661565/fullres.webp"]),
 # ------------------------------------------------------------ Island Rentals
 "island-rentals": dict(type="coastal", over=dict(
   brand="Island Rentals", place="Orange Beach · Gulf Shores", tel="251 333 9967",
   eyebrow="Boutique beach rentals on the Alabama Gulf Coast", h1="White sand,", h1em="turquoise water.",
   unit_label="Home", units=["Any home", "Orange Beach", "Gulf Shores", "Large groups"],
   intro=("Welcome", "A boutique local team<br>that treats your stay like their own.",
          "63 homes and condos in Orange Beach and Gulf Shores. Prices include all fees, our own team cleans every home, and the quilts and linens are fresh for every guest."),
   homes=("Featured", "The homes", [
     ("The Yacht Club", "Gulf Shores · 4 bedrooms · sleeps 20"),
     ("Caribe Penthouse 4", "Orange Beach · penthouse · sleeps 12"),
     ("Turtle's Nest", "Orange Beach · 3 bedrooms · 4 baths"),
     ("Blessing On The Bay", "Orange Beach · sleeps 13"),
     ("The Beach Club Cottage 30", "Gulf Shores · sleeps 12")]),
   band=("Outside", "The beach, the bay,", "the pool. Your pick."),
   amen=["All fees included", "In-house cleaning team", "Fresh quilts every stay", "Book direct"],
   slider=("More stays", "Condos &amp; cottages", [
     ("Gulf Shores · sleeps 12", "Water + Woods"), ("Orange Beach · sleeps 8", "Shoalwater 503"),
     ("Orange Beach · sleeps 8", "The Breakers, Unit 31"), ("Orange Beach", "The Oasis 1705"),
     ("Gulf Coast", "Villages of Mariner Lakes 16")]),
   moments=("The Gulf Coast", "A day with Island Rentals", [
     ("Mornings", "Coffee on the balcony and the first walk on the sand."),
     ("Days", "Beach, bay or pool, with everything you need already there."),
     ("Evenings", "Sunset on the water, then back to fresh linens.")]),
   quote=("63 homes · all fees included", "“The price you see is the price you pay.”", "Every home, every stay"),
   perks=[("All fees included", "Direct only"), ("Boutique local team", "Orange Beach, AL"), ("Talk to us", "251 333 9967")]),
   hero=IR + "cat-gulf-front.jpg",
   photos=[SL + "451295/1714396498_image.jpeg", SL + "440269/1716758530_image.jpeg",
           SL + "894803/1783708667_image.jpeg", SL + "910861/1772919919_image.jpeg",
           SL + "737259/1714390680_image.jpeg",
           SL + "1048246/1783711992_image.jpeg", SL + "907221/1736747956_image.jpeg",
           SL + "440268/1719683684_image.jpeg", SL + "440282/1777423679_image.jpeg",
           SL + "1136199/1792780492_image.jpeg",
           IR + "city-beach-access.jpg", IR + "cat-1br.jpg", IR + "cat-gulf-front.jpg"]),
}

HERO_CSS = ".hero .heroimg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}"


def make(slug):
    p = P[slug]
    t = dict(build.TYPES[p["type"]], **p["over"])
    photos = p["photos"]
    n = [0]

    def ph(label):
        u = photos[n[0] % len(photos)]
        n[0] += 1
        alt = html.escape(html.unescape(label.replace("Photo: ", "")), quote=True)
        return f'<div class="m"><img src="{u}" alt="{alt}" loading="lazy" onerror="this.remove()"></div>'

    build.ph = ph
    out = build.page(p["type"], t)
    hero = f'<img class="heroimg" src="{p["hero"]}" alt="" fetchpriority="high" onerror="this.remove()">'
    out = out.replace("</svg>", "</svg>\n " + hero, 1).replace("</style>", HERO_CSS + "</style>", 1)
    out = out.replace(f"STR Booster demo template: {p['type']}.", f"STR Booster prospect demo: {slug} (template {p['type']}).")
    d = ROOT / slug
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(out)
    print("wrote", d / "index.html", "photo slots", n[0])


if __name__ == "__main__":
    for s in (sys.argv[1:] or P):
        make(s)
