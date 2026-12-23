# odyhibit.com

Personal portfolio site, built with [Hugo](https://gohugo.io/) and the
[PaperMod](https://github.com/adityatelange/hugo-PaperMod) theme (vendored in `themes/PaperMod`).

## Writing

```sh
hugo server -D                                        # preview at http://localhost:1313 (includes drafts)
hugo new content projects/my-project/index.md         # new project (uses archetypes/projects.md)
hugo new content posts/my-write-up.md                 # new blog post
```

New pages start as `draft: true`. Set `draft: false` to publish.
Put images for a project in its folder (`content/projects/my-project/`) and reference them by file name.

Project front matter supports `tech`, `repo`, and `demo`; they render as chips and links
under the title (`layouts/_partials/project_info.html`).

## Deploying

Pushing to `main` builds and deploys through `.github/workflows/hugo.yml`.
One-time setup: in the GitHub repo, go to **Settings → Pages → Source** and select **GitHub Actions**.
The custom domain is set in `static/CNAME`.
