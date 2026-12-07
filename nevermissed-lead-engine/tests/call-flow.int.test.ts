/**
 * Integration test for the after-hours-first test flow (real Postgres).
 * Runs only when TEST_DATABASE_URL points at a disposable database.
 */
import { beforeAll, beforeEach, describe, expect, it } from "vitest";
import { DateTime } from "luxon";

const url = process.env.TEST_DATABASE_URL;
if (url) process.env.DATABASE_URL = url;

describe.skipIf(!url)("after-hours-first call flow (integration)", () => {
  let prisma: typeof import("@/lib/db").prisma;
  let runDailyPlanner: typeof import("@/lib/jobs/planner").runDailyPlanner;
  let recordCallOutcome: typeof import("@/lib/jobs/scoring").recordCallOutcome;
  const hours = Object.fromEntries(["tue", "wed", "thu", "fri", "sat"].map((d) => [d, [{ open: "09:00", close: "19:00" }]]));

  beforeAll(async () => {
    ({ prisma } = await import("@/lib/db"));
    ({ runDailyPlanner } = await import("@/lib/jobs/planner"));
    ({ recordCallOutcome } = await import("@/lib/jobs/scoring"));
  });
  beforeEach(async () => {
    await prisma.task.deleteMany();
    await prisma.leadScore.deleteMany();
    await prisma.callAttempt.deleteMany();
    await prisma.sequenceEnrollment.deleteMany();
    await prisma.leadContact.deleteMany();
    await prisma.lead.deleteMany();
    await prisma.settings.deleteMany();
    await prisma.auditLog.deleteMany();
    await prisma.lead.createMany({
      data: [
        { id: "s1", name: "Salon One", phoneE164: "+16146390001", timezone: "America/New_York", openingHours: hours, hoursKnown: true, stage: "NEW" },
        { id: "s2", name: "Salon Two", phoneE164: "+16146390002", timezone: "America/New_York", openingHours: hours, hoursKnown: true, stage: "NEW" },
      ],
    });
  });

  it("plans only the after-hours call first, 30–90 minutes after closing", async () => {
    const r = await runDailyPlanner();
    expect(r.planned).toBe(2);
    const calls = await prisma.callAttempt.findMany();
    expect(calls.map((c) => c.type)).toEqual(["B", "B"]);
    for (const c of calls) {
      const t = DateTime.fromJSDate(c.scheduledAt, { zone: "America/New_York" });
      const mins = t.hour * 60 + t.minute - 19 * 60;
      expect(mins).toBeGreaterThanOrEqual(30);
      expect(mins).toBeLessThanOrEqual(90);
    }
    expect((await prisma.lead.findUniqueOrThrow({ where: { id: "s1" } })).stage).toBe("TESTING");
  });

  it("answered after hours: Cold straight away, no business-hours call", async () => {
    await runDailyPlanner();
    const b = await prisma.callAttempt.findFirstOrThrow({ where: { leadId: "s1", type: "B" } });
    const r = await recordCallOutcome({ callId: b.id, outcome: "ANSWERED_AI_OR_SERVICE" });
    expect(r.tier).toBe("COLD");
    expect(await prisma.callAttempt.count({ where: { leadId: "s1", type: "A" } })).toBe(0);
    expect((await prisma.lead.findUniqueOrThrow({ where: { id: "s1" } })).stage).toBe("COLD");
  });

  it("unanswered after hours: books the business-hours call at a peak time, then scores Hot or Warm", async () => {
    await runDailyPlanner();
    const b1 = await prisma.callAttempt.findFirstOrThrow({ where: { leadId: "s1", type: "B" } });
    expect((await recordCallOutcome({ callId: b1.id, outcome: "NO_ANSWER_NO_VOICEMAIL" })).tier).toBeNull();
    const a1 = await prisma.callAttempt.findFirstOrThrow({ where: { leadId: "s1", type: "A" } });
    expect(a1.status).toBe("SCHEDULED");
    expect(a1.windowLabel).toMatch(/peak/i);
    const t = DateTime.fromJSDate(a1.scheduledAt, { zone: "America/New_York" });
    expect(t.hour).toBeGreaterThanOrEqual(10);
    expect(t.hour).toBeLessThan(19);
    // Logging the same after-hours call again doesn't book a second one.
    await recordCallOutcome({ callId: b1.id, outcome: "NO_ANSWER_NO_VOICEMAIL" });
    expect(await prisma.callAttempt.count({ where: { leadId: "s1", type: "A" } })).toBe(1);
    // Missed both: Hot.
    expect((await recordCallOutcome({ callId: a1.id, outcome: "BUSY" })).tier).toBe("HOT");

    // Salon Two: missed after hours, answered in the day: Warm.
    const b2 = await prisma.callAttempt.findFirstOrThrow({ where: { leadId: "s2", type: "B" } });
    await recordCallOutcome({ callId: b2.id, outcome: "VOICEMAIL_FULL" });
    const a2 = await prisma.callAttempt.findFirstOrThrow({ where: { leadId: "s2", type: "A" } });
    expect((await recordCallOutcome({ callId: a2.id, outcome: "ANSWERED_HUMAN" })).tier).toBe("WARM");
  });
});
