# GitHub publication

Use a new repository such as `supply-chain-intelligence` with default branch `main`. Start private if you want to review the preview before public release. The GitHub archive contains the website, aggregate results, Power BI report source, rebuild scripts, tests and executive files. Keep the full local archive off GitHub. A ZIP uploaded as a single repository file will not run the dashboard or workflows.

## Authorize a repository

1. Sign into [GitHub](https://github.com/new) and create the repository. Initialize it with a README to create the main branch if using Codex web. Review any existing files before importing the project.
2. Open [Codex web](https://chatgpt.com/codex) with your ChatGPT account. Connect GitHub, choose the correct account, and grant the Codex GitHub app access to the selected repository. Allow the requested permissions needed for branches and pull requests. A read-only GitHub connection in ChatGPT cannot push changes.
3. Select the repository in the Codex environment. Supply the GitHub archive in that workspace or import the extracted files locally with GitHub Desktop. A new session may not have access to the files in this conversation. Keep hidden files such as `.github/workflows` and `.gitignore`. The root should contain README.md, site and PowerBI side by side.
4. Request a branch and pull request. Review changes, check that the raw data and model are excluded, and merge after tests pass. Workflow-file changes can require extra permissions. If the app lacks them, commit the two reviewed workflow files yourself through GitHub Desktop. Do not paste tokens, passwords or one-time codes into chat.

## Publish only the dashboard

1. Review the dashboard and confirm that the aggregate results can be shared. GitHub Pages may be publicly accessible even for a private repository. Availability depends on plan and repository visibility.
2. Select **Settings → Pages → Build and deployment → Source → GitHub Actions**.
3. Select **Actions → Publish dashboard → Run workflow** and choose `main`. The manually triggered workflow stages only `site/index.html`. A regular push runs checks without publishing.
4. Open the URL shown in the completed deployment. Verify the 29.02% rate, the 451 hits at 20 daily reviews and the 43.81% scenario. Add that verified URL to the README. To update the site, merge changes and manually run the workflow again.

Power BI Service requires a separate Microsoft sign-in and workspace. Publishing the web dashboard does not publish the PBIP or the underlying model.

[OpenAI GitHub access](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt) · [Codex cloud](https://developers.openai.com/codex/cloud/) · [GitHub Pages configuration](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) · [Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
