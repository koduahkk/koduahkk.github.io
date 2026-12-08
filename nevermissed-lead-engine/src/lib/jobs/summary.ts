/**
 * Daily summary email to the owner: what the engine did yesterday and what's
 * waiting for a person (replies, demos). Sent once per day; safe to trigger
 * from both Vercel Cron and Inngest.
 */
import { DateTime } from "luxon";
import { prisma } from "@/lib/db";
import { getSettings } from "@/lib/settings";
import { getProvider } from "@/lib/email/provider";
import { normalizeEmail } from "@/lib/suppression";
import { audit } from "@/lib/audit";
import { appUrl } from "@/lib/utils";

export type SummaryData = {
  day: string; // e.g. "Mon, Dec 7"
  found: number;
  callsDone: number;
  callsAnswered: number;
  tiers: { HOT: number; WARM: number; COLD: number; DEAD: number };
  emailsSent: number;
  demosBooked: number;
  replies: { leadId: string; name: string; text: string }[];
  waitingReplies: number;
  scheduledToday: number;
  notes: string[];
};

const ANSWERED = new Set(["ANSWERED_HUMAN", "ANSWERED_AI_OR_SERVICE"]);

/** Plain-text + HTML body (pure, unit tested). */
export function formatSummary(d: SummaryData, links: { app: string; lead: (id: string) => string }) {
  const lines = [
    `NeverMissed Lead Engine: ${d.day}`,
    "",
    `Salons found: ${d.found}`,
    `Test calls made: ${d.callsDone} (${d.callsAnswered} answered)`,
    `Scored: ${d.tiers.HOT} Hot, ${d.tiers.WARM} Warm, ${d.tiers.COLD} Cold${d.tiers.DEAD ? `, ${d.tiers.DEAD} dead numbers` : ""}`,
    `Emails sent: ${d.emailsSent}`,
    `Demos booked: ${d.demosBooked}`,
    `Calls scheduled today: ${d.scheduledToday}`,
    "",
  ];
  if (d.replies.length) {
    lines.push(`New replies (${d.replies.length}):`);
    for (const r of d.replies) lines.push(`- ${r.name}: "${r.text}"  ${links.lead(r.leadId)}`);
    lines.push("");
  }
  lines.push(d.waitingReplies ? `${d.waitingReplies} repl${d.waitingReplies === 1 ? "y is" : "ies are"} waiting in your inbox: ${links.app}/inbox` : "No replies waiting.");
  if (d.notes.length) lines.push("", "Heads-up:", ...d.notes.map((n) => `- ${n}`));
  const text = lines.join("\n");

  const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const row = (k: string, v: string | number) => `<tr><td style="padding:4px 16px 4px 0;color:#5E5A53">${esc(k)}</td><td style="padding:4px 0;font-weight:600">${esc(String(v))}</td></tr>`;
  const html = `<!doctype html><html><body style="margin:0;background:#F5F2EC;font-family:Inter,Segoe UI,Helvetica,Arial,sans-serif;color:#0E0E0C">
<div style="max-width:560px;margin:0 auto;padding:24px 16px">
<p style="margin:0 0 4px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#5E5A53">NeverMissed Lead Engine</p>
<h1 style="margin:0 0 16px;font-size:22px">${esc(d.day)}</h1>
<table style="border-collapse:collapse;font-size:15px">
${row("Salons found", d.found)}${row("Test calls made", `${d.callsDone} (${d.callsAnswered} answered)`)}${row("Hot / Warm / Cold", `${d.tiers.HOT} / ${d.tiers.WARM} / ${d.tiers.COLD}`)}${row("Emails sent", d.emailsSent)}${row("Demos booked", d.demosBooked)}${row("Calls scheduled today", d.scheduledToday)}
</table>
${d.replies.length ? `<h2 style="margin:24px 0 8px;font-size:17px">New replies</h2>${d.replies.map((r) => `<p style="margin:0 0 10px;font-size:14px"><a href="${esc(links.lead(r.leadId))}" style="color:#08703A;font-weight:600">${esc(r.name)}</a><br>${esc(r.text)}</p>`).join("")}` : ""}
<p style="margin:24px 0"><a href="${esc(links.app)}/inbox" style="display:inline-block;background:#2BD67B;color:#0E0E0C;text-decoration:none;font-weight:600;padding:10px 16px;border-radius:8px">${d.waitingReplies ? `Open inbox (${d.waitingReplies} waiting)` : "Open the app"}</a></p>
${d.notes.length ? `<p style="font-size:13px;color:#5E5A53">${d.notes.map(esc).join("<br>")}</p>` : ""}
</div></body></html>`;
  return { subject: `${d.replies.length ? `${d.replies.length} new repl${d.replies.length === 1 ? "y" : "ies"} · ` : ""}${d.tiers.HOT} Hot leads · ${d.day}`, text, html };
}

export async function collectSummary(now = new Date()): Promise<SummaryData> {
  const settings = await getSettings();
  const zone = settings.general.plannerTimezone;
  const today = DateTime.fromJSDate(now, { zone }).startOf("day");
  const y = today.minus({ days: 1 });
  const win = { gte: y.toJSDate(), lt: today.toJSDate() };

  const [runs, calls, scores, emailsSent, demos, replies, waitingReplies, scheduledToday, lastRun] = await Promise.all([
    prisma.sourcingRun.aggregate({ where: { runDate: y.toISODate()! }, _sum: { found: true } }),
    prisma.callAttempt.findMany({ where: { status: "COMPLETED", executedAt: win }, select: { outcome: true } }),
    prisma.leadScore.findMany({ where: { computedAt: win }, select: { leadId: true, tier: true }, orderBy: { computedAt: "asc" } }),
    prisma.emailMessage.count({ where: { sentAt: win } }),
    prisma.auditLog.count({ where: { action: "lead.stage", createdAt: win, meta: { path: ["stage"], equals: "DEMO_BOOKED" } } }),
    prisma.emailEvent.findMany({ where: { type: "REPLIED", occurredAt: win }, include: { lead: { select: { id: true, name: true } } }, take: 10 }),
    prisma.emailEvent.count({ where: { type: "REPLIED", handled: false } }),
    prisma.callAttempt.count({ where: { status: "SCHEDULED", scheduledAt: { gte: today.toJSDate(), lt: today.plus({ days: 1 }).toJSDate() } } }),
    prisma.sourcingRun.findFirst({ orderBy: { createdAt: "desc" } }),
  ]);
  const latest = new Map<string, string>();
  for (const s of scores) latest.set(s.leadId, s.tier);
  const tiers = { HOT: 0, WARM: 0, COLD: 0, DEAD: 0 };
  for (const t of latest.values()) tiers[t as keyof typeof tiers]++;
  const notes = (lastRun?.notes ?? []).filter((n) => /stopped|fully searched|budget|no matching|couldn't/i.test(n));

  return {
    day: y.toFormat("ccc, LLL d"),
    found: runs._sum.found ?? 0,
    callsDone: calls.length,
    callsAnswered: calls.filter((c) => c.outcome && ANSWERED.has(c.outcome)).length,
    tiers,
    emailsSent,
    demosBooked: demos,
    replies: replies.filter((r) => r.lead).map((r) => ({ leadId: r.lead!.id, name: r.lead!.name, text: String((r.payload as { text?: string } | null)?.text ?? "").replace(/\s+/g, " ").slice(0, 160) })),
    waitingReplies,
    scheduledToday,
    notes,
  };
}

/** Send yesterday's summary once (idempotent per day). */
export async function sendDailySummary(now = new Date()) {
  const settings = await getSettings();
  const to = normalizeEmail(settings.general.summaryEmail);
  if (!to) return { sent: false, reason: "No summary email set (Settings → General)." };
  const day = DateTime.fromJSDate(now, { zone: settings.general.plannerTimezone }).toISODate()!;
  const already = await prisma.auditLog.findFirst({ where: { action: "summary.sent", entityId: day } });
  if (already) return { sent: false, reason: "Already sent today." };
  const sender = await prisma.senderIdentity.findFirst({ where: { active: true }, orderBy: { createdAt: "asc" } });
  if (!sender) return { sent: false, reason: "No active sender identity (Settings → Email)." };

  const data = await collectSummary(now);
  const app = appUrl();
  const { subject, text, html } = formatSummary(data, { app, lead: (id) => `${app}/leads/${id}` });
  const provider = await getProvider(settings.email.provider);
  await provider.send({ from: { name: "NeverMissed Lead Engine", email: sender.email }, to, subject, text, html, headers: {}, token: `summary-${day}` });
  await audit(null, "summary.sent", { type: "Summary", id: day }, { to });
  return { sent: true, to };
}
