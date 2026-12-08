# NeverMissed Lead Engine

Internal sales tool for the **NeverMissed AI Receptionist**. It finds salons, proves they miss calls with two test calls, scores them, and runs email outreach that cites the exact missed call times.

```
Import (Google Places / CSV) → enrich website → daily planner (50/day)
  → Call A (in-hours peak) + Call B (30–90 min after close)
  → score HOT / WARM / COLD / DEAD → email sequence or Instagram/walk-in tasks
  → replies → demo → trial → customer
```

## Stack

Next.js 15 (App Router) + TypeScript, Tailwind CSS, shadcn/ui-style components (Radix), PostgreSQL via Supabase (auth + RLS) with Prisma, Inngest for background jobs, Twilio (Voice, Lookup), Resend or SendGrid, Google Places API (New), Luxon for time zones. All timestamps are stored in UTC.

## Quick start (demo, no API keys)

Requires Node 20+ and a Postgres database (local or Supabase).

```bash
cd nevermissed-lead-engine
npm install
```

```bash
cp .env.example .env
```

Set `DATABASE_URL`, `DIRECT_URL` and `APP_ENCRYPTION_KEY` in `.env` (generate the key with `openssl rand -base64 32`). Keep `DEMO_MODE="true"` for local demos.

```bash
npx prisma migrate deploy
```

```bash
npm run db:seed
```

```bash
npm run dev
```

Open http://localhost:3000 and pick a seeded user: **Alex Admin**, **Casey Caller** or **Vic Viewer**.

The seed creates 20 fictional salons in 8 cities. Every tier and pipeline stage is represented: emails sent, opened, replied and unsubscribed, a do-not-call number, Instagram/walk-in tasks, and calls scheduled for the coming days. Phone numbers use the reserved 555-01xx range and emails use the reserved `.example` domain, so nothing can reach a real business. Email sending defaults to the **console** provider, which logs emails to the server output instead of sending them.

## Environment variables

Every variable is documented in [`.env.example`](.env.example).

| Variable | Required | Purpose |
|---|---|---|
| `DATABASE_URL`, `DIRECT_URL` | yes | Postgres. On Supabase, use the pooled URL (6543, `?pgbouncer=true`) and the direct URL (5432) for migrations. |
| `APP_URL` | yes | Public base URL for unsubscribe and tracking links and Twilio callbacks. |
| `APP_ENCRYPTION_KEY` | yes | Encrypts API keys saved in Settings; signs links and demo cookies. |
| `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` | prod | Supabase Auth (magic link). |
| `DEMO_MODE` | dev | Seeded-user login. Ignored in production unless `ALLOW_DEMO_IN_PRODUCTION=true`. |
| `INNGEST_EVENT_KEY`, `INNGEST_SIGNING_KEY` / `INNGEST_DEV` | jobs | Background jobs. |
| `PLANNER_CRON_TZ` | no | Time zone for the 7:00 planner and 3:00 Places refresh. |
| `GOOGLE_PLACES_API_KEY` | import | Places search and refresh. |
| `TWILIO_*` | optional | Browser calling, automated mode, line-type lookup. |
| `RESEND_*` / `SENDGRID_*` | sending | Email provider and signed event webhooks. |
| `INBOUND_WEBHOOK_TOKEN` | replies | Protects `/api/webhooks/email/inbound`. |
| `IMAP_*` | optional | IMAP polling for replies, instead of webhooks. |

API keys can also be pasted into **Settings → Integrations**. They are stored AES-256-GCM encrypted and are never sent to the browser. Environment variables always take precedence.

## Background jobs

| Job | Schedule | Code |
|---|---|---|
| Daily salon finding (only once set up and switched on) | 06:00 (`PLANNER_CRON_TZ`) | `src/lib/jobs/sourcing.ts` |
| Daily call planner | 07:00 (`PLANNER_CRON_TZ`) | `src/lib/jobs/planner.ts` |
| Email dispatcher (queue, space and send due steps) | every 5 min | `src/lib/jobs/email.ts` |
| Automated-call sweeper (only when automated mode is on) | every minute | `src/lib/jobs/automated.ts` |
| Website enrichment (per new lead, plus hourly backfill) | event + hourly | `src/lib/jobs/enrich.ts` |
| Google Places cache refresh (older than 30 days) | 03:00 | `src/lib/jobs/places.ts` |
| IMAP reply poller | every 5 min | `src/lib/jobs/imap.ts` |

**Run them locally with Inngest.** Start the dev server:

```bash
npm run dev
```

Then, in a second terminal (with `INNGEST_DEV=1` in `.env`):

```bash
npm run inngest:dev
```

The Inngest dashboard at http://localhost:8288 shows every function and lets you trigger crons by hand.

**Run them without Inngest.** Each job is a plain function, so it can be run once from the CLI:

```bash
npm run jobs:planner
```

```bash
npm run jobs:emails
```

Also available: `jobs:sourcing`, `jobs:enrich`, `jobs:refresh-places`, `jobs:imap` and `jobs:automated-calls`. In the UI, Admins have **Run planner now** (Today's Calls) and **Send due emails now** (Sequences).

## Daily salon finding

Settings → **Salon finding** controls an automatic 6:00 job that adds new salons from Google Places every day, ready for the 7:00 planner.

**Before it can run, you choose:**
- **Territories:** a state, with any city (random each day) or specific cities.
- **Categories:** hair, nail, barber, beauty, spa, lash/brow.
- **Filters:** a minimum rating, a minimum number of reviews, and an editable list of chains to skip.
- **Limits:** how many new salons per day (default 50) and a hard cap on Google searches per day (default 60).

It stays off until territories and categories are set and you switch it on. **Find salons now** runs it once by hand.

**How it searches.** Google returns at most 60 results per query, so each territory is split into small map tiles (default 3 km) and searched from the center outward. Progress is saved after every page, per territory and per category, so each day continues into new ground and a crash never repeats a paid search.

**Territories** are a state, with either **any city** or **specific cities**:
- **Any city:** each day it works through the state's cities in a new random order, remembering how far it got in each.
- **Specific cities:** only the cities you pick.

The city list (every US city of 15,000+ people, at least 15 per state, with coordinates) is bundled in `src/lib/sourcing/us-cities.json`, so picking a city costs no Google searches. Each city's search radius is sized from its population: 5 km for a small town, up to 25 km for a big metro. City data: [GeoNames](https://www.geonames.org), CC BY 4.0, via the `all-the-cities` package.

**What it skips:** duplicates (same phone number or place ID), places that are permanently closed, listings with no phone, and anything your filters exclude.

**What it reports:** each run is logged with what it found and skipped, and the dashboard shows "X of 50 found today". When a territory is fully searched, it tells you to add another.

Tests: `tests/sourcing.test.ts` covers tiling, the per-category progress, filters and the setup checks. `tests/sourcing-job.int.test.ts` runs the whole job against a real database with a stand-in for Google; it runs only when `TEST_DATABASE_URL` is set:

```bash
TEST_DATABASE_URL=postgresql://postgres:postgres@localhost:5432/nm_test npm test
```

## Business rules

**Test order: after hours first.**
1. **Call 1, after hours.** The planner books it 30–90 minutes after the salon's final closing time, in its local time zone.
   - **Answered** (a person, an AI receptionist or an answering service): the salon is **Cold**, because it already has coverage. No second call is made.
   - **Not answered** (no answer, voicemail or busy): Call 2 is booked automatically.
2. **Call 2, business hours.** It goes in the next busy peak while the salon is open: Saturday 10am–1pm, or weekdays 12–1pm or 5–7pm. If hours never overlap a peak, it goes mid-shift.

**Scoring** (`src/lib/scoring/engine.ts`; editable in Settings → Scoring, with a live grid of every Call 1 × Call 2 pair):
- **DEAD:** a disconnected or wrong number. The lead moves to Lost.
- **COLD:** Call 1 was answered.
- **HOT:** Call 1 and Call 2 were both missed. A basic voicemail can drop this to Warm (a setting).
- **WARM:** Call 1 was missed but Call 2 was answered.
- The reason uses salon-local times, e.g. `Missed Tue 12:40pm (no answer, no voicemail) · No after-hours coverage Mon 7:45pm (voicemail full)`.

**Scheduling** (`src/lib/scheduler/slots.ts`, `planAfterHoursCall` and `planInHoursCall`):
- Split hours, closing after midnight and daylight-saving changes are handled.
- Unknown hours fall back to Tue–Sat 9–19, and those calls are flagged.
- A shared load map caps calls per 15-minute window.

**After scoring:**
- HOT and WARM salons with an email are auto-enrolled in the sequence.
- Those without one get Instagram DM and walk-in tasks with the same missed-call proof.

## Running it hands-off (no human callers)

With **Settings → Calling → Automated test-call mode** on and **Mobile numbers: Skip them**, nobody needs to make or review calls:

1. **6:00:** salon finding adds new salons.
2. **Planning:** the planner checks each number with Twilio Lookup and plans only landlines, business VoIP and toll-free numbers. Mobiles and unknown types are skipped; they stay **New** with their phone type shown, and aren't auto-tested. The planner keeps checking until the day's quota is full.
3. **Call 1 (after hours) and, if unanswered, Call 2 (business hours):**
   - Placed by the dialer every minute through Inngest.
   - Silent: if a person answers, the call hangs up at once.
   - Results are final and scored straight away. Turn on "Ask a person to review unclear automated results" if you want a check.
4. **Scoring:** a voicemail counts as a missed booking. "Basic voicemail downgrades HOT" is off by default, since a machine can't hear what a greeting says.
5. **Outreach:** Hot and Warm salons with an email get the sequence by email.
6. **Daily summary:** an email each morning to **Settings → General → Daily summary email** covering yesterday's calls, scores, emails, replies and demos, with links to the replies waiting.

**What it needs:** Twilio (3 keys and a number), Inngest (for the every-minute dialer and the 5-minute email sender), Resend with a sending domain, a demo booking link, and real sign-in. Have a lawyer review automated test calls in your target states before switching them on.

## Compliance built in

- **Do-not-call and suppression list.** Checked before every call (planner, queue preflight, browser dialer, automated dialer) and every email (enroll, queue, send). Unsubscribes and complaints can never be removed.
- **CAN-SPAM.**
  - Sending is blocked until a physical business address is set.
  - Every email carries the address and a one-click unsubscribe link, plus `List-Unsubscribe` and `List-Unsubscribe-Post` headers (RFC 8058).
  - Unsubscribes take effect immediately.
  - A bounce, complaint, unsubscribe or reply stops the sequence.
  - Sends happen only in the lead's local business window, with per-mailbox daily limits (default 40) and random spacing.
- **Automated calls.** Off by default, behind a toggle with a persistent TCPA warning.
  - Every call runs a Twilio Lookup line-type check first; mobile or unknown numbers go to a human caller.
  - The TwiML is a silent `<Pause>` then `<Hangup>`: no artificial or prerecorded voice is ever played.
  - If AMD detects a person, the call ends immediately.
  - Greetings are recorded only when enabled, only in states you allow, and never in all-party-consent states.
  - Ambiguous classifications are flagged for human review in the Call Queue.
- **Google Places.** Only `place_id` is stored permanently. Other fields are cached with `placesRefreshedAt`, refreshed after 30 days, and can be refreshed by hand on the lead page.
- **Webhooks.** Each one is verified:
  - Twilio: `X-Twilio-Signature` plus an HMAC per call.
  - Resend: Svix signature.
  - SendGrid: ECDSA signature.
  - Inbound replies: shared token.
  - Click redirects are HMAC-signed, so they can't be used as an open redirect.
- **Database access.** The RLS migration denies Supabase's `anon` and `authenticated` roles; the app reaches the database only server-side through Prisma.
- **Audit log.** Stage changes, outcomes, settings changes, enabling automated calling, suppressions and more.

> Automated calling rules (TCPA and state laws) vary. Confirm with a lawyer before enabling automated mode or call recording.

## Roles

- **Admin**: everything, including settings, imports, the planner, sequences and the team.
- **Caller**: Call Queue, outcomes, notes, tasks, stage changes, do-not-call.
- **Viewer**: read-only.

Invite people in Settings → Team. With Supabase Auth, the first person to sign in on an empty database becomes Admin. After that, only invited emails can sign in.

## Tests

```bash
npm test
```

The unit tests cover (salon finding is covered in its own section above):

- **Scoring engine**: every tier, local-time reasons, editable rules.
- **Time-slot scheduler**: four US zones, closing times of 17:00, 19:00, 20:30 and 21:00, split hours, after-midnight closes, unknown hours, DST, never in the past, the 15-minute capacity cap across 50 salons, existing calendar load.
- **Suppression checks**: phone/email normalization, `+tag` and domain matching, invalid input.
- **Other**: merge fields and sections, the CAN-SPAM composer, send-slot allocation and send windows, Twilio AMD classification, website enrichment extraction, Google hours parsing, and CSV mapping.

`npm run typecheck` runs TypeScript.

## Deploying to Vercel

Vercel runs `npm run vercel-build`, which applies migrations (`prisma migrate deploy`), loads demo data when `SEED_DEMO_DATA=true` **and** the database has no users yet (redeploys never wipe data), then builds the app.

1. **Supabase**: create a project. Under *Connect → ORMs → Prisma*, copy:
   - `DATABASE_URL`: the **Transaction pooler** URL (port 6543), with `?pgbouncer=true&connection_limit=1` appended.
   - `DIRECT_URL`: the **Session pooler** URL (port 5432). Don't use the "Direct connection" host: it is IPv6-only and Vercel's build can't reach it.
2. **Vercel**: import the GitHub repo, set **Root Directory** to `nevermissed-lead-engine`, and add the environment variables:
   - `DATABASE_URL`, `DIRECT_URL`, `APP_ENCRYPTION_KEY` (from `openssl rand -base64 32`).
   - For a demo deployment: `DEMO_MODE=true`, `ALLOW_DEMO_IN_PRODUCTION=true`, `SEED_DEMO_DATA=true`. Anyone with the link can sign in as Admin, so use this only with fake data.
   - `APP_URL` is optional; it defaults to the Vercel production domain.
3. To deploy a branch other than `main`, set it under *Settings → Git → Production Branch*, then redeploy.
4. **Going live with real data**:
   - Remove `DEMO_MODE`, `ALLOW_DEMO_IN_PRODUCTION` and `SEED_DEMO_DATA`.
   - Add `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
   - In Supabase Auth, set the Site URL and add `https://<domain>/auth/callback` as a redirect URL.
   - Clear the demo tables (`npx prisma migrate reset` against that database), then sign in first so you become Admin.
5. **Daily morning routine (built in)**: `vercel.json` schedules Vercel Cron to call `/api/cron/morning`, which finds new salons and then plans the day's calls. Set `CRON_SECRET` (any long random string) in Vercel so only Vercel can trigger it. The schedule `0 11 * * *` is in UTC: 6:00 New York in winter, 7:00 in summer. On the free Hobby plan Vercel may start it any time within that hour. Change it in `vercel.json` for other time zones.
6. **Optional, the other background jobs**: install the Inngest Vercel integration (it sets `INNGEST_EVENT_KEY` / `INNGEST_SIGNING_KEY`) and sync `https://<domain>/api/inngest`. Until then, use *Run planner now* and *Send due emails now* in the UI.
7. Point provider webhooks at the URLs in Settings → Integrations.

## Project layout

```
prisma/              schema, migrations (init + Supabase RLS), seed
src/lib/scoring      pure scoring engine
src/lib/scheduler    pure time-slot scheduler
src/lib/email        merge fields, CAN-SPAM composer, send allocation, providers, templates
src/lib/jobs         planner, scoring side effects, email engine, enrichment, Places, automated calls, IMAP
src/lib/twilio       client, AMD classification, webhook auth
src/inngest.ts       Inngest functions (thin wrappers around src/lib/jobs)
src/app/(app)        pages: dashboard, leads, calls, queue, sequences, inbox, tasks, settings
src/app/api          Inngest, webhooks, tracking, unsubscribe, Twilio token
tests/               Vitest unit tests
```
