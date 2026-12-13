# Dashboard deployment

[Open the live dashboard](https://ak-dev70.github.io/Supply-Chain-Intelligence/) · [View the published branch](https://github.com/AK-Dev70/Supply-Chain-Intelligence/tree/gh-pages) · [Check the deployment](https://github.com/AK-Dev70/Supply-Chain-Intelligence/actions/runs/49141404456)

GitHub Pages serves the standalone HTML dashboard from the root of `gh-pages`. This branch contains `index.html`, `.nojekyll` and the upstream MIT notice. The project source, reports and checks live on `main`. A change to `main` alone does not refresh the site.

## Update the current site

1. Regenerate `site/index.html` on a development branch if the data or template changed. Run the [release and browser checks](Validation.md) and review the aggregate data for public sharing.
2. Merge the tested changes into `main`. Wait for the Project checks workflow to pass.
3. In a separate checkout of `gh-pages`, replace the root `index.html` with the verified `site/index.html` from `main`. Preserve the license and `.nojekyll`. Commit and push the change to `gh-pages`.
4. Check **Actions → pages build and deployment**. Once it succeeds, open the live URL. For this dataset, expect 29.02% OTIF, 451 hits at 20 reviews per day and a 43.81% default recovery scenario.

Keep the full local ZIP, embedded model, generated SQL inserts and raw records outside the public repository. The website uses aggregate results and requires no account or database server.

## Optional switch to an Actions publishing workflow

The [manual workflow](../.github/workflows/pages.yml) provides another publishing method. To switch, select **Settings → Pages → Build and deployment → Source → GitHub Actions**. Then choose **Actions → Publish dashboard → Run workflow** on `main`. The workflow stages only `site/index.html`. After switching, repeat that workflow for future updates.

Power BI Service publication is separate. It requires a Microsoft workspace and permissions to share the model.

[GitHub Pages publishing settings](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
