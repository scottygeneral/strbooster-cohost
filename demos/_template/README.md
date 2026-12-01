# Demo site templates (hotel style, approved by David Dec 1 2026)

All templates share the Linda's Beach v3 layout David approved. Each agency type changes the palette, fonts, hero art, wording and section content, based on one of David's hotel references.

## Step 1 in the pipeline: pick the template by agency type

| Agency type | Template | Based on | Look |
|---|---|---|---|
| Beach / coastal / island | coastal.html | Constance Hotels | bright, airy, sea blue |
| Mountain / cabin / ski / forest | mountain.html | The Brecon (Adelboden) | dark alpine, timber, copper; seasons section |
| Lake / countryside / vineyard / farm | lakeside.html | Castello del Sole (Ascona) | cream, olive, estate calm |
| City / historic town / urban apartments | city.html | Grand Hotel Miramare | classic, burgundy and brass |

Rule: choose by where most of the prospect's units are. If it's mixed (like Linda: beach cottages + downtown homes), use the main collection's template and put the second collection in the slider section. Luxury villas use the template for their setting (beach villa = coastal, hill villa = lakeside).

To make a demo: copy the template to `demos/<prospect>/index.html`, then swap the brand, phone, homes, reviews and every photo slot (`<div class="m">`, replace the span with an `<img>`), and add the hero video (search terms are in the HTML comment). To change a template itself, edit `build.py` and run it; don't hand-edit the generated files. `hotel-style-v3.html` is the original Linda page for reference. Previews: shot-*.png and full-*.png.

## Layout (keep it)
1. Fixed transparent header: Menu (left), centered spaced-caps logo + town, phone + outlined Book button (right). Turns solid after the hero. Menu opens a full-screen overlay.
2. Hero: full-screen video (or a high-quality photo), short eyebrow, one-line H1 with an italic accent, booking bar docked at the bottom (check in, check out, guests, home, Book).
3. Short intro line ("Your second home in ...").
4. Numbered homes (01, 02, ...) in an offset grid.
5. Full-bleed photo band with a short line.
6. Secondary collection as a horizontal slider (if they have one).
7. Mornings / Days / Evenings (the area).
8. One big guest quote with rating and review count.
9. "Book direct" block in the brand colour: perks + inquiry form.
10. Footer.

## Style rules
- Fonts: Cormorant Garamond (headings) + Jost (body). Palette: warm paper, ink, one deep accent (sea blue for Linda). Swap the accent per prospect.
- Minimal copy. David rejects wordy pages and anything that looks like a shop.
- Use the prospect's own homes, reviews and promises.
- Always: noindex meta, "Concept by STR Booster, not the official site" badge, phone layout checked for overflow (grid children need min-width:0).

## Hosting
Put it at `demos/<prospect>/index.html` on branch claude/project-thread-sassuk (draft PR 31, never merge). David's Vercel project rebuilds the preview on every push.

## Outreach
Email copy pattern: /mnt/project-files/sales/demo-site-lindas-beach.md. Never name GHL; the upsell is "a full sales and marketing system that drives bookings 24/7". No prices.
