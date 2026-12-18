#!/usr/bin/env bash
# Run from the repository root with the site's Ruby bundle installed.
set -euo pipefail

export JEKYLL_ENV=production
bundle exec jekyll build --config _config.yml,scripts/pages.yml
rm -f _site/CNAME _site/package-lock.json

# Protect the app association and file verification endpoints on Pages.
cat > _site/_headers <<'EOF'
/.well-known/apple-app-site-association
  Content-Type: application/json
EOF
for file in google*.html; do
  [[ -f "$file" ]] || continue
  cmp "$file" "_site/$file"
  cp "_site/$file" "_site/${file%.html}.txt"
  printf '/%s /%s.txt 200\n' "$file" "${file%.html}" >> _site/_redirects
done

for path in index.html 404.html en/404.html sitemap.xml feed.xml robots.txt \
            .well-known/apple-app-site-association; do
  test -s "_site/$path" || { echo "Missing public file: $path" >&2; exit 1; }
done
for path in moxie scripts tests vendor node_modules Gemfile .git _worker.js; do
  test ! -e "_site/$path" || { echo "Unexpected publish path: $path" >&2; exit 1; }
done
