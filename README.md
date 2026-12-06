# Kairat’s Field Notes — TSIS #01

A static, four-language personal portfolio for Software Engineering. The public bundle has no forms, account logic, tracking, private documents, or required external assets.

## Run and review

1. Run `python3 build.py` to regenerate all 28 pages (seven routes in English, Russian, Kazakh and German).
2. Run `python3 tests/check_static.py` to check page structure, locale routes, assets, data handling and the size budget.
3. Run `python3 -m http.server 8000 --directory site` for a local preview. Open `http://localhost:8000/`, `/ru/`, `/kk/` and `/de/`. Each locale includes seven HTML pages; for example `/projects.html` and `/kk/projects.html`.
4. Review public facts and translations before launch. Do not infer the school, exact program title or a teacher approval. Update the shared content data, not individual generated HTML pages.

## Deploy on InfinityFree

1. In your own InfinityFree account, create or open the free hosting account and subdomain. Do not purchase hosting or enter student ID into your hostname.
2. In its File Manager, open the domain's `htdocs` folder. Upload the **contents** of `site/` at that level, including any subdirectories. Do not upload Git history, reports, tests, personal files or credentials. If a default index page conflicts, rename the host's default index after verifying it is only the welcome page.
3. Confirm working HTTPS in the control panel, then open the public `https://` URL. On the live site, check all four locales, section links, keyboard navigation, mobile layout, and the GitHub link. Check whether host-added scripts or cookies affect the privacy statement.
4. Save real launch screenshots and update the hosted-test row, report and demo file. The local screenshots are not proof of launch.

Official references: [InfinityFree](https://www.infinityfree.com/), [File placement](https://forum.infinityfree.com/t/why-are-my-files-deleted-after-uploading-them/49310), [HTTPS](https://forum.infinityfree.com/t/how-to-get-free-ssl-https-on-infinityfree/49323/).

## Source map

- `content.json` (four locales), `build.py` (shared page template), `site/` (uploadable output)
- `site/assets/`: shared styling, optional slide animation and original artwork
- `docs/`: requirements, wireframes and editable Mermaid diagrams
- `tests/`: dependency-free structural checks; results recorded in the report
- `evidence/prototype/`: preserved first usable build; never upload to the live host

The Interests page includes a four-work gallery with a short caption and an extended visual reading for each drawing in each language. Use its buttons or Left/Right when the controls have focus. Without JavaScript all four works remain visible in a list. Reduced motion disables the slide effects. No CSS framework or packages to install. See the assets license note before reuse.

## Submission documents

- [Project report](submission/01_Report.pdf)
- [AI evidence](submission/03_AI_Evidence.pdf)
- [Demo information](submission/04_Demo.txt)
