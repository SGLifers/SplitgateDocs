# Documentation site maintenance

The public site is https://sglifers.github.io/SplitgateDocs/.

## Editing and publishing

Edit the existing Markdown in `docs/`, `README.md`, dataset reference, or frame index. No second copy of the documentation is maintained. For generated native inventory pages, edit the JSON and run:

```text
python tools/render_native_indexes.py
python tools/validate_native_reference.py
```

The **Documentation site** workflow builds pull requests without deploying them. A push to `main` automatically builds, checks all generated internal links/anchors, and deploys the site. **Actions → Documentation site → Run workflow** can republish unchanged content. A failed build or validation leaves the last successful site in place. Publication uses GitHub's standard Pages artifact and deployment actions, without a generated-content branch.

GitHub Pages must remain configured with **Source: GitHub Actions** in the repository settings. The `github-pages` environment limits deployment to `main`.

## Presentation

- `_config.yml`: project URL, default layout, Markdown plugins, and source exclusions.
- `_data/navigation.yml`: sidebar groups and links. Use published URLs including `.html` for regular Markdown pages; the layout adds the project base path.
- `_layouts/docs.html`: shared semantic layout, navigation, page source links, and page contents container.
- `assets/site/`: local CSS, a small progressive-enhancement script, and favicon. No remote fonts, analytics, or runtime services.
- `index.html`: directory-style landing page; substantive reference content stays in its original Markdown files.

Jekyll and its standard Markdown plugins are supplied by `actions/jekyll-build-pages`. No Node package installation or custom Jekyll plugins are required. Optional front matter keeps existing source pages unchanged. Relative Markdown links are rewritten to published URLs, including the explicitly configured directory URLs for the README indexes. Code examples containing Liquid syntax should use `{% raw %}` / `{% endraw %}` if needed.

Wide tables scroll within the content area. Navigation, code blocks and tables remain usable without JavaScript; JavaScript adds a mobile navigation toggle, page contents, table scrolling containers, and readable status badges.

## Local preview

The GitHub Actions build is the canonical build. If Ruby/Jekyll are already available, build with the GitHub Pages gem environment and validate `_site` using:

```text
python tools/validate_site.py _site --baseurl /SplitgateDocs
```

Serve the built directory beneath `/SplitgateDocs/` so project-relative URLs match production. Build output and Jekyll caches are ignored by Git.
