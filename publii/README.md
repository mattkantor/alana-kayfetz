# Blog (Publii)

Alana writes in the Publii desktop app and clicks **Sync**. Publii pushes the built blog to its own repo, and Cloudflare deploys it to **blog.alanakayfetz.com**. The nav and footer link back to alanakayfetz.com.

## One-time setup

1. **Theme:** run `publii/package-theme.sh`. In Publii, open Tools & Plugins > Themes > Install theme and choose `publii/alana-theme.zip`.
2. **Site:** create a new site in Publii and pick the **Alana** theme.
3. **Blog repo:** create an empty GitHub repo called `mattkantor/alana-kayfetz-blog`.
4. **Publii > Server:** choose Git and set:
   - **Website URL:** `https://blog.alanakayfetz.com/`
   - **Repository:** the blog repo URL, branch `main`
   - **Username + token:** a GitHub fine-grained token with Contents: read/write on the blog repo
5. **Cloudflare:** create a Pages project from the blog repo with no build command and output directory `/`. Under Custom domains, add `blog.alanakayfetz.com`.
6. **Main site:** connect its Pages project to `mattkantor/alana-kayfetz`, with no build command and output directory `/`.
7. Write a post and click **Sync**.

## When the site's nav, footer or CSS changes

Run `publii/package-theme.sh`, reinstall the zip in Publii, then click Sync. The theme copies these from `residents/index.html` and `css/site.css`, so blog pages won't pick up changes until you do this.

## Importing newsletters from Kit

`publii/import/kit-posts.xml` is a WordPress export file. Import it in Publii under Tools & Plugins → WordPress importer. Each post contains just the personal letter from the email: the greeting, Kit promos and footer are removed. Images are downloaded from Kit's CDN during the import.

To rebuild it with newer emails:

    KIT_API_KEY=... python3 publii/import/kit_fetch.py          # writes publii/import/kit_broadcasts.json (gitignored)
    python3 -I publii/import/build_wxr.py publii/import/kit_broadcasts.json import.csv publii/import/kit-posts.xml

`import.csv` is Kit's broadcast stats export. Only rows marked `public` become posts.
