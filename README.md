# Vizancia website

This is a dependency-free static website for Vizancia. It can be hosted from the repository root (including GitHub Pages) without a build step.

## Structure

- `index.html`, `campus.html`, `learn.html`, `parents/`, `homeschool/`, and `programs.html` are the current marketing landing pages. `teachers/` supplies the free classroom pilot, and `releases.html` separates published 4.2 availability from the upcoming iOS and Android 4.3 (13) candidates. The Programs page presents guided workplace, family, homeschool, coaching, and web-only incubator offers through an email-based enquiry flow. The Campus and Learn & Train experiences use `assets/campus.css` and `assets/learn.css`; the parent experience keeps its layout and interactions in `parents/parents.css` and `parents/parents.js`.
- `resources/` is the AI Learning Hub. The original guides use `resources/resources.css`. The index and research articles use `resources/research.css` and `resources/resources.js`. Link to `/resources/#research` to open the research filter.
- `about.html`, `methodology.html`, `editorial-policy.html`, `accessibility.html`, and `changelog.html` are technical trust pages.
- `assets/privacy-consent.js` and `assets/privacy-consent.css` provide website privacy choices. The v8 script must run synchronously in the head. It starts with denied consent, honours Global Privacy Control and permits measurement on a short list of marketing pages after an adult opts in. See [measurement setup](docs/MEASUREMENT_SETUP.md) for the eligibility rules and checks. The offline classroom projection has no consent or measurement script.
- `sitemap.xml`, `robots.txt`, and `404.html` are deployment metadata and error handling.

## Publishing checklist

1. Update the visible review date and `sitemap.xml` when a page changes.
2. Keep product claims tied to a current app-store listing, screenshot, or internal release note. Do not add ratings, testimonials, credentials, or performance claims without verification.
3. For research-based articles, preserve the source link and identify the source’s audience, date, and limitations.
4. Test keyboard navigation, reduced motion, narrow mobile widths, the Website privacy link, and both store links before publishing.
5. Have the privacy policy, consent implementation, and terms reviewed by qualified counsel for the jurisdictions where you advertise.
6. Before accepting payment for a guided program, confirm the written scope, taxes, participant or licence limits, payment method, cancellation terms, third-party costs, and delivery details described on the Programs page.

## Rebuilding the 2027 outlook

Run `python3 scripts/build-ai-outlook.py` with the development packages in
`scripts/requirements-pdf.txt`. The script uses the site fonts and links to
sources in the same order as the corresponding articles. Review each page in
`output/pdf/ai-literacy-outlook-2027.pdf` and check the sources before copying
the PDF to `resources/`. The December 22 revision replaces the initial forecasts with dated, sourced
benchmarks. Compare future releases only after checking the definitions,
survey populations and reference periods. Keep the source list and the
article’s JSON-LD citations in the same order. Record any human review only
after the reviewer has checked the primary records and final wording.

## Visual direction

- Treat the Campus and virtual-world experience as the benchmark for the site's personality: playful, exploratory, and grounded in the real product.
- Prefer real app screenshots paired with world-building, pathways, and clear movement through the experience.
- Use original character art as guides or wayfinding, not as unrelated decoration.
- Keep the surrounding marketing layout clean and credible. Avoid templated status pills, excessive badges, generic AI imagery, and gratuitous glass or gradient effects.
- The Learn experience should visibly communicate its winding path of connected lesson nodes and the feeling of making progress through a journey.

## Maintainability roadmap

The site currently has repeated navigation and footer markup in legacy pages. The new resource and trust pages share a CSS vocabulary but remain plain HTML so they can deploy immediately. The next maintainability step should be a small static-site generator (Eleventy or Astro) with shared partials for navigation, footer, metadata, and consent. Migrate one page at a time, compare rendered output, then remove duplicated templates once the generated pages are verified.

## Release review

See [the September 2026 review](docs/WEBSITE_REVIEW_2026-09-13.md) for verified facts, remaining owner/legal decisions, and the cross-repository release gate. `data/app-releases.json` records iOS and Android separately. Run `npm run build`; GitHub Actions runs this same gate for pushes and pull requests. The root remains deployable on GitHub Pages; `dist/` is the allowlisted private-preview output and excludes internal review documents and tooling.


## App and website consistency

The December 13 review found [iOS 5.0 on the Canadian App Store](https://apps.apple.com/ca/app/vizancia/id6759349861).
[Google Play](https://play.google.com/store/apps/details?id=com.vizancia.app) showed
an update on November 29 without a public version number. App source snapshots and
store evidence have different fields in `data/app-releases.json`.

Both reviewed 5.0 implementations require an adult personal-use declaration,
the Adult / Lifelong Learner stage, a single profile, completed onboarding and
Classroom Mode off. Choosing a school stage withdraws consent. Website choices
are separate. Live receipt of app events has not been verified.

The reviewed iOS disclosure export reflects the updated school-stage rule.
For iOS 5.0 the renderer qualifies the automatic screen reporting assurance.
Verify the distributed configuration against [Firebase’s guidance](https://firebase.google.com/docs/analytics/screenviews)
before removing the qualification. Preserve the unmodified source export.

The app owns its privacy wording. This site owns website measurement, support,
program and Sandbox disclosures. To refresh the shared iOS text:

1. In the iOS checkout, run `python3 Scripts/export_website_disclosures.py /path/to/website/data/ios-app-disclosures.json` after reviewing the app policy.
2. In this checkout, run `npm run sync:ios`, then `npm run build`.
3. Review curriculum counts and store evidence in `data/app-releases.json` and
   the visible release and landing pages. Do not change the published iOS or
   Android records just because a candidate or Firebase project exists.
4. From the iOS checkout, run the same export command with `--check` to prove
   that the website JSON still matches the Swift source.

`npm run build` rejects stale shared iOS HTML, obsolete no-analytics-SDK claims,
obsolete release claims and differences between visible support
answers and their structured FAQ metadata. The JSON contains public disclosure
text and provenance only; do not copy app source, internal documents or learner
records here. The separate GitHub Pages learning site has no measurement script;
vizancia.com retains its existing strict opt-in Analytics and Ads implementation.

## Checking a release

Use `node scripts/release-check.mjs IOS_REPO ANDROID_REPO` for an additional
local check of the recorded commits and build settings. A newer checkout can
include unreleased work. Review future updates against independently verified
store listings. Keep the privacy policy at https://vizancia.com/privacy.html.

Serve `dist/` locally and run `npm run audit:responsive` on a Mac with Chrome.
Set `VIZANCIA_PREVIEW_URL` when the local server uses a port other than 4173.
The check covers 320, 360, 390, 768 and 1440 CSS pixels. Also test keyboard
navigation, assistive technology and print output on the target devices.

## Evidence to Action classroom publication

The December 13, 2026 garden revision builds on the October 25 classroom pilot.
The complete packet is 30 pages. The separate
teacher guide and student handouts are 15 pages each. The 27-slide offline
projection follows the same four-session sequence and staged answer release.
The shorter `school-garden-pamphlet.pdf` is a separate classroom activity.
Print both sides on landscape Letter paper, flip on the short edge and fold
the sheet in half so that the botanical plate faces out.
The original `can-we-trust-this-pilot.pdf` URL remains a byte-identical alias of
`evidence-to-action-complete.pdf` for existing outreach links.

The core uses prepared, explicitly authored AI exchanges and a complete paper
route. A live demonstration is optional, adult-operated and subject to local
approval. Students frame the problem independently, report the AI contribution,
question and check original records, improve the brief, inspect a prepared
revision and explain their final decision. Independent work and coached
revision stay separate. Feedback is descriptive, not an automated score.

Teacher page T14 explains the design rationale using EEF, IES, OECD and UNESCO
references. These inform instructional choices; no endorsement, school-board
approval, brain-health benefit or measured programme effect is asserted.
The optional delayed recall activity is additional to the four-period core.
Timings need educator dry runs. Agreed accessibility supports remain available.

Source and build:

- `data/evidence-to-action-studio.json`: current publication content.
- `data/evidence-to-action.json`: unchanged original fictional evidence and
  historical edition-1 teaching excerpts.
- `scripts/build-classroom-studio.py --publish`: creates current PDF exports.
- `scripts/build-classroom-projection.py`: generates the matching projection.
- `scripts/requirements-pdf.txt`: development-only Python dependencies.
- `scripts/pdf_assets/`: Inter fonts, the garden pea plate, attribution, layout notes and the slide template.
- `assets/fonts/caslon/`: Libre Caslon Text and its licence for the website and PDFs.

Render every PDF page, verify teacher/student separation and compare the twelve
original evidence records before copying exports to `teachers/activity/`.
`data/classroom-publication.json` records output hashes, sizes and page counts.
Run `npm run build` after copying the reviewed PDFs and rebuilding the slides.
The old `build-evidence-to-action.py` remains an historical edition-1 builder;
do not overwrite the current public packet with its outputs.

The linked Figma document is a historical review composition. The current
PDFs come from the local renderer and JSON model. The website preview uses
pages 1, 6, 19 and 27 from the complete packet. To regenerate these previews,
run the following commands from the website root after rebuilding the packet.

```sh
for preview in '1 cover' '6 lesson' '19 records' '27 writing'; do
  page=${preview% *}
  name=${preview#* }
  pdftoppm -scale-to 1120 -f "$page" -l "$page" -singlefile -png output/pdf/evidence-to-action-complete.pdf "assets/fieldwork/$name"
done
```

The homepage pairs Campus and Learn screenshots from the 5.0 iPad and iPhone simulators.
The teacher page uses the packet cover and the two totals from record S03.
It shares `assets/pro-pages.css` and `assets/home.css` with the homepage.
Keep classroom-specific layout and preview controls in `assets/fieldwork/`.
The offline projection and printed documents retain their publication design.
