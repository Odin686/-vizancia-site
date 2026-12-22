# Website measurement setup

The production site uses one consent-controlled Google tag. Do not add a second
tag snippet or bypass the notice to satisfy a tag scanner.

## Destinations

| Setting | Value |
| --- | --- |
| Production hosts | `vizancia.com`, `www.vizancia.com` |
| GA4 property | Vizancia — `545697150` |
| Web stream | Vizancia Website — `15262203589` |
| Measurement ID | `G-Z5P9FY92DE` |
| Google Ads tag | `AW-18320211414` |

`assets/privacy-consent.js` uses `AW-18320211414` as the combined tag loader ID,
then configures both Analytics and Ads destinations. The former standalone
`G-Z5P9FY92DE` loader returns 404 after the tags were combined; do not switch the
loader back to that ID. Google code loads only after acceptance, including a
valid saved acceptance. Essential-only choices, withdrawal and Global Privacy
Control keep measurement disabled. Google Signals and personalised-advertising
signals remain disabled. Preview and localhost origins never load production
tags.

## Page and audience limits

The v8 allowlist covers only the homepage, About, Releases, Parents and Homeschool
on the two production HTTPS origins. Keep the tag off forms, the Learning Hub,
teacher materials, Campus, Learn, privacy, support and Sandbox pages. New
routes are excluded by default. A previous adult choice does not override
the page list. These exclusions and renewed opt-in affect measured traffic.

Visitors can choose **Essential only** or declare they are 18 or older and
accept measurement. On shared browsers, choose Essential only. This is a
self-declaration. It does not establish a visitor’s age or parental permission.
The choice expires after 180 days. An old acceptance without the declaration
requires a new choice. Old refusals still apply. Blocked storage keeps the tag off.
The homepage footer control reopens the options. Withdrawal clears eligible
first-party cookies and reloads a tagged page. A choice applies to one origin.

Review the actual Google account configuration, enhanced measurement, URL
redaction, consent settings, retention and campaigns before deployment.
Do not include personal data in URLs. Run real event checks with authorized
adult test traffic only. No student measurement is required.

## Events and conversion goals

| Event | Meaning | Google Ads use |
| --- | --- | --- |
| `vizancia_engaged_visit` | Ten accumulated seconds with the page visible after consent; once per document | Base event only |
| `ads_conversion_engagement` | GA4 custom event derived from the engaged-visit base event | Primary website engagement conversion |
| `app_store_click` | Click to the iOS App Store after consent | Secondary observation; not an installation |
| `play_store_click` | Click to Google Play after consent | Secondary observation; not an installation |

The GA4 configuration records page views. Do not queue a second manual page
view. For visits, use the website property's Sessions metric. The ten-second
event measures qualifying documents, so one session can include several.

The two store events explicitly target the web stream. Only the Vizancia iOS
and Android listings qualify. The custom link_url parameter contains a
canonical listing URL. The actual button retains its campaign parameters.
In GA4 Admin, open Custom definitions and look for an event-scoped dimension
whose parameter is `placement`. If missing, create it as **Store button**.
In Explore, filter Event name to the two store events and break Event count
down by Store button and Session source / medium. The eight placements are
`home_hero`, `home_download`, `parents_hero`, `parents_download`, `parents_sticky`,
`homeschool_hero`, `homeschool_download` and `releases`. Earlier versions grouped
both non-sticky buttons on each family page under one page label.

Verify the website property under Google Ads links. Keep personalized
advertising off. Check existing conversions before importing either click
event as a secondary action. Avoid importing the generic outbound click or
adding direct Ads click snippets, which could duplicate measurement.

In GA4 **Admin → Events → Create event**, edit the existing
`ads_conversion_engagement` definition for the website stream:

1. `event_name` **equals** `vizancia_engaged_visit`.
2. `page_location` **matches regular expression**
   `^https?://(www\.)?vizancia\.com(/|$)`.
3. Keep **Copy parameters from the source event** enabled.

Keep `ads_conversion_engagement` marked as a key event and imported into Google
Ads. Do not retain the previous `page_view` / `contains www.vizancia.com` rule:
it misses the canonical apex hostname and does not measure engaged traffic.

Website campaigns use campaign-specific **Engagements** goals. Store-click
actions remain secondary; app campaigns use their platform's installation
action instead. Android Google Play installs are primary and the duplicate
Android Firebase `first_open` action is secondary. The iOS campaign uses its
Firebase `first_open` action. Website code cannot verify an app installation.

Use **One** conversion per ad interaction for website engagement. Multiple
qualifying page views should not inflate the number of converted ad clicks.

## Release and validation

GitHub Pages publishes the repository root from `main`. Merge the website code
and save the matching GA4 rule as part of the same rollout.

1. Run `npm run build`. The privacy tests verify consent, refusal, GPC,
   withdrawal, production-host restrictions and visible-time qualification.
2. Verify the live page loads `privacy-consent.js?v=8` after Pages finishes.
3. In a browser without measurement blockers, connect Tag Assistant to
   `https://vizancia.com/`. Choose **I’m 18+ and accept** and keep the page
   visible for ten seconds. Verify both tag destinations and the
   `vizancia_engaged_visit` event. In GA4 Realtime/DebugView, verify the derived
   `ads_conversion_engagement` event as well.
4. Click each store link and verify its corresponding click event. A test visit
   without an ad click is not evidence of an attributed Google Ads conversion.
5. In a fresh consent state, verify **Essential only** loads no Google tag or
   measurement requests; verify the same with Global Privacy Control enabled.
6. Monitor GA4 collection and Google Ads conversion diagnostics after data has
   processed. New imported events may take time to appear in Ads reports.

Tag Assistant's automatic scanner may report no tag before consent or when a
browser blocker prevents Google requests. Do not weaken privacy controls to
make that scanner pass. A real post-consent event check is still required.

## App measurement and privacy wording

Reviewed December 13, 2026. The iOS 5.0 source includes FirebaseCore and
FirebaseAnalyticsCore 12.19.2. The public store evidence and separate Android
source review are recorded in `data/app-releases.json`.

The iOS Analytics property is `545830472`, stream `16052353335`. It is separate
from website property `545697150`. A configured iOS conversion action or a
website store click does not prove an app installation, consent or event receipt.
No live eligible-adult receipt has been verified. Do not bypass adult consent
or exclude these unmeasured users from the disclosure simply to populate reports.

The iOS client is default-off and configures Firebase only for eligible consent:
completed onboarding, Adult / Lifelong Learner, one learner profile, Classroom Mode off,
and a separate 18+ declaration of use only for the adult's own learning on a
personal device. Multiple profiles and Classroom Mode suspend collection.
Choosing any school level withdraws consent. A return to the adult level
requires fresh confirmation. The app records five fixed tab names and SDK
technical data after consent. Additional automatic screen views may occur
on iOS 5.0. Keep this caveat until the distributed version is verified.
Learning records, written text, grade level and local IDs are excluded.
Withdrawal stops collection and writes a local denial before saving the profile.
Reset All Progress preserves consent preferences and is not server-side deletion.

The October 17, 2026 app property review recorded 2-month event retention, 14-month user retention,
reset on new activity on, Google signals off and granular location/device data
on. Aggregated reports have separate retention. These values must not be copied
to the website-property disclosure without checking that property's settings.
The property also contains Android; no property-wide setting was changed here.

Shared wording is imported as `data/ios-app-disclosures.json` from the iOS Swift
policy source and rendered with `npm run sync:ios`. The build checks for drift.
The native policy and its GitHub Pages learning/support site remain separate in
scope from this marketing website's Google Analytics/Ads consent and Sandbox
notice. Website acceptance never enables app analytics. Keep store labels,
platform metadata and event-receipt validation as separate release gates.
