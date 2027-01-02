# STR Booster Claude Skills

Free Claude skills for short-term rental hosts and property managers, one folder per skill.
Download them ready to upload at **https://strbooster.com/skills**.

**[📦 Get the starter pack by email](https://strbooster.com/?utm_source=github&utm_medium=readme&utm_campaign=skills-folder#get-the-playbook)**: every skill in one download, a setup checklist so you install them in the right order, and one email when a new skill drops. Free.

| Journey step | Skill | What it does |
|---|---|---|
| 2. The brain | [the-brain](the-brain/) | Interviews you for goals, revenue and costs, then works out NOI, value, cap rate and targets in `business-brain.md`, with who your guest is and why they pick you. |
| 3. Optimize your listings | [ota-listing-copywriter](ota-listing-copywriter/) | Writes listing titles, summaries, "The space" and neighborhood highlights for Airbnb, Vrbo, Booking.com and direct sites, written for your ideal guest. Synced copy: the original lives in [str-booster-skills](https://github.com/scottygeneral/str-booster-skills). |
| 5. Marketing and sales | [marketing-plan](marketing-plan/) | Builds next month's marketing plan from your real reviews, photos and local events: four weeks of one past-guest email and two social posts a week, a guest circle with a welcome sequence, a five-minute enquiry reply, and an offer check before any discount. Method from *Booked Solid*. |
| 8. Guest experience | [guest-experience](guest-experience/) | Turns the brand promise and the ideal guest into a Guest Experience Storyboard: six panels, a Pre Stay / Stay / After Stay checklist, and 12 beats with the exact messages. |

Single-file kits for the other steps live in [`assets/kits/`](../assets/kits/). The site packages
those as skills too.

## Install

1. Download the skill's `.zip` from strbooster.com/skills (don't unzip it).
2. In Claude, open Settings, find Skills, and upload the `.zip`.
3. Ask for what you want. Claude picks the skill up on its own.

## Adding a skill

Add a folder here with a `SKILL.md` (front matter `name` and `description`) and any scripts or
templates it uses, then point a journey step at it in `scripts/playbook_content.py` as
`skill:<folder>`. `scripts/build-public.py` zips it to `/skills/<folder>.zip` on every deploy.
