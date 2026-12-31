# How to edit your Moon Exploration site (no coding needed)

Everything you can change is a plain text file. After you save a change on GitHub, the site rebuilds by itself and is live in about a minute. If you make a typo that breaks a file, the build fails and **the old site stays live**, so you can't break the public site.

## Where things live

| I want to change… | Open this file |
|---|---|
| Any English text (headlines, services, FAQ, stories) | `content/en.json` |
| Any 繁體中文 text | `content/zh-hant.json` |
| Any 日本語 text | `content/ja.json` |
| Events (add / remove) | `data/events.json` |
| Booking link, email, WhatsApp, social links | `data/site.json` |
| Photos and logo | `static/assets/` (replace the file, keep the same name) |
| Colours, spacing, fonts | `static/css/site.css` (ask Claude to help) |

## Edit text (the 4 clicks)
1. On GitHub, open the repo `hayleyhsieh/moon-exploration` and click the file (e.g. `content/en.json`).
2. Click the pencil icon (Edit).
3. Change the words **between the quotation marks**. Don't delete quotes, commas or brackets.
4. Click **Commit changes**. Wait about a minute, then refresh your site.

Tips
- Each language file has the same structure, so a sentence in `en.json` has a twin in `zh-hant.json` and `ja.json`. Change all three if you want all languages updated.
- Inside a sentence, use curly quotes “ ” instead of straight quotes " so the file stays valid.
- `<em>word</em>` makes a word gold. Keep it only where you see it now.
- To preview before it goes live, use Cloudflare's branch preview (edit on a new branch) or just ask Claude to check the change first.

## Add an event
1. Open `data/events.json` and click Edit.
2. Copy one whole block from `{` to `}` (including the comma after it), paste it under the last event, and change the date (`YYYY-MM-DD`), time, link, and the title/place/description in the three languages.
3. Commit. Events appear in order on the **Events** page and in the **Next up** strip on the homepage. Past events move to "Past" automatically.

## Change the main tagline or the moon-walk
- Hero lines: `hero` section of each language file (`quote`, `h1`, `sub`).
- Number of footsteps: `N = 8` in `build.py` (ask Claude).

## Ask Claude instead
You can open the Moon Exploration project in Claude and say things like "add this event", "change the coaching page intro to…", "add a testimonial from…", or "translate this into Japanese". Paste the file or give the repo and Claude can hand back the edited file.

## Run it on your own computer (optional)
Needs only Python 3: `python3 build.py` creates the `dist/` folder; `cd dist && python3 -m http.server` then open http://localhost:8000.


## Added in round 3
- **Music (DJ Ice Bath page):** edit `data/music.json`. `singles` and `albums` each have title, Listen link and cover file name (covers live in `static/assets/`). Leave `"cover": ""` if there is no cover yet. `"latest": true` shows the "Latest" tag.
- **Social icons and LINE / WeChat:** edit `data/site.json`. An icon only appears once its `url` is filled in (Instagram, Threads, TikTok). Add `"line"` and `"wechat"` IDs to show those contact icons.
- **Underlined "Play":** wrap a word in double square brackets in any `content/*.json` string, like `[[Play]]`.
- **New pages:** CliftonStrengths, Enneagram and Get Unstuck are the `strengths`, `enneagram` and `unstuck` blocks in each `content/*.json`.

## Added in round 5
- **Client quotes:** `data/testimonials.json` (groups: coaching, workshop; `"home": true` shows a quote on the homepage).
- **Music buttons:** `data/music.json` → `platforms` (paste Spotify / Apple Music / YouTube Music links; empty ones fall back to the Linktree).
- **LINE:** `data/site.json` → `line_url`. **WeChat:** put your ID in `wechat` and drop `wechat-qr.png` into `static/assets/`. The page lives at `/wechat/` (hidden from Google and the menu).
- **New pages:** Speaking, LEGO® Serious Play®, Client stories. Text lives in `content/*.json` under `speaking`, `lego`, `testipage`.
- **Search box** is built automatically from your page text. No setup.
- **Calm mode / larger text** buttons are in the footer and are remembered per visitor.

## Hidden page: Hayley's Get Unstuck Gym (Hayley 的解除卡關練功室)
- Address: `/unstuck-gym/` (English), `/zh-hant/unstuck-gym/`, `/ja/unstuck-gym/`. It isn't in the menu, search box, sitemap or Google.
- The old `/unstuck-handbook/` addresses are in the student surveys and redirect here. Keep those redirects.
- Words, passphrases and video IDs: `content/handbook.json`. Capitals and spaces in the passphrase don't matter.
- The passphrase is a fun gate, not real security, so don't put anything private on the page.
