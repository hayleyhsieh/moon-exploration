# Publishing and moving hayleyhsieh.com from Canva (step by step)

Your Canva site stays live until the very last step, so nothing breaks while you set up.

## A. Put the files on GitHub (10 min)
1. Open your private repo `hayleyhsieh/moon-exploration` on github.com (if it's missing, create a new private repo with that name).
2. Click **Add file → Upload files**, drag in the **contents** of the unzipped `moon-exploration-site` folder (including the `content`, `data`, `static` folders, `build.py`, `.gitignore`, and the two `.md` guides). Commit.

## B. Create the site on Cloudflare Pages (10 min, free)
1. Sign up at cloudflare.com, then **Workers & Pages → Create → Pages → Connect to Git**, and choose the repo.
2. Build settings: Framework preset **None**, Build command `python3 build.py`, Build output directory `dist`. Save and deploy.
3. If the build fails with a syntax error, open **Settings → Variables and Secrets** and add `PYTHON_VERSION` = `3.12` (the repo also has a `.python-version` file that does the same). Redeploy.
4. You get a free address like `moon-exploration.pages.dev`. **Review the whole site there, in all three languages, on your phone too.** Fix anything with Claude before going further.

## C. Switch the domain (only when you're happy)
Because your domain was bought through Canva, the cleanest route is to keep it registered with Canva and point its nameservers to Cloudflare. Canva's help says changing nameservers disconnects the domain from your Canva website, so the Canva site stops the moment you do this. It's the point of no return, so do it when the new site is ready.
1. In Cloudflare: **Add a domain** → `hayleyhsieh.com` → Free plan. Cloudflare scans and copies existing DNS records.
2. **Check these records before moving**, especially any `MX` / `TXT` records for your email (support@hayleyhsieh.com) and Google/email verification records. In Canva, open **Domain settings → Manage → DNS records** and compare with what Cloudflare imported. Add anything missing in Cloudflare. If email stops working after the switch, this is why.
3. Cloudflare shows you 2 nameservers. In Canva: Domain settings → Manage → Advanced → **Change nameservers**, paste the two from Cloudflare, Save.
4. In Cloudflare Pages → your project → **Custom domains** → add `hayleyhsieh.com` and `www.hayleyhsieh.com`.
5. Wait (minutes to a few hours). Visit https://hayleyhsieh.com. Done. Canva still renews the domain; you can cancel the Canva website plan separately if it's billed on its own, but check Canva's billing page before cancelling.

If anything goes wrong, in Canva choose **Reconnect** to Canva's nameservers and your old site comes back.

## D. After it's live (AI and search discovery)
- Google Search Console: add `https://hayleyhsieh.com`, submit `https://hayleyhsieh.com/sitemap.xml`.
- Bing Webmaster Tools: add the site (it also feeds several AI search tools).
- Update your Linktree, LinkedIn, YouTube and Google Business profile to link to hayleyhsieh.com, and keep your name/title identical everywhere ("Hayley Hsieh, Founder, Executive Coach & Business Consultant").
- Ask a few friends to mention you in their own words on their sites or LinkedIn posts. AI answers lean on what other sources say about you.

## E. Changing things later
Every time you commit a change to the `main` branch on GitHub, Cloudflare rebuilds and publishes automatically in about a minute. You never touch Cloudflare again. To edit text, open the file on github.com (for example `data/events.json` for events), click the pencil icon, edit, and **Commit changes**. Or ask Claude and upload the new zip.
