#!/bin/sh
# Refreshes the Publii theme from the live site (CSS, nav, footer, tracking) and zips it.
# Install/update in Publii: Tools & Plugins > Themes > Install theme > publii/alana-theme.zip
set -eu
cd "$(dirname "$0")"
SRC=../residents/index.html
# The blog lives on blog.<domain>, so site-relative links in the copied nav/footer must point back at the main site.
SITE=$(grep -o 'rel="canonical" href="https://[^/"]*' ../index.html | sed 's|.*href="||')
# Publii requires assets/css/main.css and serves it, plus its own custom CSS, as style.css
cp ../css/site.css alana/assets/css/main.css
sed -n '/^<nav>/,/^<\/nav>/p' "$SRC" > alana/partials/nav.hbs
sed -n '/^<footer>/,/^<\/footer>/p' "$SRC" > alana/partials/footer.hbs
sed -n '/<!-- Google tag/,/<!-- End Meta Pixel Code -->/p' "$SRC" > alana/partials/tracking.hbs
sed -i '' "s|href=\"/|href=\"$SITE/|g" alana/partials/nav.hbs alana/partials/footer.hbs
for f in nav footer tracking; do [ -s alana/partials/$f.hbs ] || { echo "couldn't extract $f from $SRC" >&2; exit 1; }; done
# Publii only refreshes a site's copy of the theme when the library version is newer, so bump it every build.
VERSION="1.0.$(date +%Y%m%d%H%M)"
sed -i '' -E "s/\"version\": \"[^\"]*\"/\"version\": \"$VERSION\"/" alana/config.json
rm -f alana-theme.zip && zip -qr alana-theme.zip alana -x '*.DS_Store'
echo "built publii/alana-theme.zip (version $VERSION)"
