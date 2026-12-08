/**
 * Daily call planner: picks the next N un-tested salons (priority territory
 * first) and books Call A + Call B for each, respecting the per-15-minute cap.
 * Safe to run more than once a day — it only tops up to the quota.
 */
import { DateTime } from "luxon";
import { prisma } from "@/lib/db";
import { getSettings } from "@/lib/settings";
import { loadFrom, planAfterHoursCall } from "@/lib/scheduler/slots";
import { audit } from "@/lib/audit";
import { autoDialable, ensureLineType, twilioLineLookup, type LineLookup } from "@/lib/twilio/linetype";
import type { LineType } from "@prisma/client";
import type { WeeklyHours } from "@/lib/domain";

export async function runDailyPlanner(opts: { now?: Date; quota?: number; territoryId?: string | null; actorId?: string | null; lookup?: LineLookup | null } = {}) {
  const settings = await getSettings();
  const now = opts.now ?? new Date();
  const planDate = DateTime.fromJSDate(now, { zone: settings.general.plannerTimezone }).toISODate()!;
  const quota = opts.quota ?? settings.general.dailyQuota;
  const territoryId = opts.territoryId === undefined ? settings.general.priorityTerritoryId : opts.territoryId;

  const already = await prisma.lead.count({ where: { plannedFor: planDate } });
  const need = Math.max(0, quota - already);
  if (!need) return { planDate, planned: 0, alreadyPlanned: already, unplannable: [] as string[], message: "Today's quota is already planned." };

  const dnc = await prisma.suppression.findMany({ where: { kind: "PHONE" }, select: { value: true } });
  // In automated mode with no human callers, mobile numbers are never tested:
  // check line types now and keep going until the quota is full of salons we can dial.
  const skipMobiles = settings.calling.automatedEnabled && settings.calling.mobileNumbers === "skip";
  const lookup = skipMobiles ? (opts.lookup !== undefined ? opts.lookup : await twilioLineLookup()) : null;
  const base = {
    stage: "NEW" as const,
    phoneE164: { not: null, notIn: dnc.map((d) => d.value) },
    calls: { none: {} },
    ...(skipMobiles ? { OR: [{ lineType: null }, { lineType: { notIn: ["MOBILE", "UNKNOWN"] as LineType[] } }] } : {}),
  };
  const take = skipMobiles ? Math.min(need * 4, 400) : need;
  const order = [{ reviewCount: { sort: "desc" as const, nulls: "last" as const } }, { createdAt: "asc" as const }];
  const first = territoryId ? await prisma.lead.findMany({ where: { ...base, territoryId }, orderBy: order, take }) : [];
  const rest =
    first.length < take
      ? await prisma.lead.findMany({
          where: { ...base, id: { notIn: first.map((l) => l.id) } },
          orderBy: [{ territory: { priority: "desc" } }, ...order],
          take: take - first.length,
        })
      : [];
  let leads = [...first, ...rest];
  let skippedMobile = 0;
  if (skipMobiles) {
    if (!lookup) return { planDate, planned: 0, alreadyPlanned: already, unplannable: [] as string[], message: "Automated mode needs Twilio to check phone types. Add your Twilio keys in Settings → Integrations." };
    const ok: typeof leads = [];
    for (const l of leads) {
      if (ok.length >= need) break;
      const t = await ensureLineType(l, lookup);
      if (autoDialable(t)) ok.push(l);
      else if (t) skippedMobile++;
    }
    leads = ok;
  }
  if (!leads.length) {
    const why = skippedMobile ? ` (${skippedMobile} were mobile or unknown numbers, which aren't auto-tested)` : "";
    return { planDate, planned: 0, alreadyPlanned: already, unplannable: [], message: `No testable salons left${why}. Find or import more salons.` };
  }

  const existing = await prisma.callAttempt.findMany({
    where: { status: "SCHEDULED", scheduledAt: { gte: now, lte: new Date(now.getTime() + (settings.calling.horizonDays + 2) * 86400_000) } },
    select: { scheduledAt: true },
  });

  // Call 1 only: after closing. The business-hours call is booked later, and
  // only if this one goes unanswered (see evaluateLead in jobs/scoring.ts).
  const load = loadFrom(existing.map((e) => e.scheduledAt));
  const planned: { id: string; at: Date; windowLabel: string; hoursAssumed: boolean }[] = [];
  const unplannable: string[] = [];
  for (const l of leads) {
    const p = planAfterHoursCall({ hours: (l.hoursKnown ? (l.openingHours as WeeklyHours) : null) ?? null, zone: l.timezone ?? settings.general.plannerTimezone, now, config: settings.calling, load });
    if (p) planned.push({ id: l.id, at: p.at, windowLabel: p.windowLabel, hoursAssumed: p.hoursAssumed });
    else unplannable.push(l.id);
  }

  const mode = settings.calling.automatedEnabled ? "AUTOMATED" : "HUMAN";
  for (const p of planned) {
    await prisma.$transaction([
      prisma.callAttempt.create({ data: { leadId: p.id, type: "B", scheduledAt: p.at, windowLabel: p.windowLabel, hoursAssumed: p.hoursAssumed, mode } }),
      prisma.lead.update({ where: { id: p.id }, data: { stage: "TESTING", plannedFor: planDate } }),
    ]);
  }
  await audit(opts.actorId, "planner.run", undefined, { planDate, planned: planned.length, unplannable: unplannable.length });
  return { planDate, planned: planned.length, alreadyPlanned: already, unplannable, message: `Planned ${planned.length} salons: ${planned.length} after-hours call${planned.length === 1 ? "" : "s"}. Unanswered ones get a business-hours call next.${skippedMobile ? ` Skipped ${skippedMobile} mobile or unknown number${skippedMobile === 1 ? "" : "s"} (not auto-tested).` : ""}` };
}
