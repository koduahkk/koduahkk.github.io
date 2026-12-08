import { describe, expect, it } from "vitest";
import { formatSummary, type SummaryData } from "@/lib/jobs/summary";

const base: SummaryData = {
  day: "Mon, Dec 7", found: 50, callsDone: 96, callsAnswered: 30,
  tiers: { HOT: 7, WARM: 9, COLD: 30, DEAD: 1 }, emailsSent: 14, demosBooked: 1,
  replies: [{ leadId: "l1", name: "Glow <Studio>", text: "Yes, let's talk Thursday" }],
  waitingReplies: 2, scheduledToday: 88, notes: ["Westerville, OH: fully searched."],
};
const links = { app: "https://app.example", lead: (id: string) => `https://app.example/leads/${id}` };

describe("daily summary email", () => {
  it("leads with replies in the subject and lists the numbers", () => {
    const r = formatSummary(base, links);
    expect(r.subject).toBe("1 new reply · 7 Hot leads · Mon, Dec 7");
    expect(r.text).toContain("Test calls made: 96 (30 answered)");
    expect(r.text).toContain("Scored: 7 Hot, 9 Warm, 30 Cold, 1 dead numbers");
    expect(r.text).toContain("https://app.example/leads/l1");
    expect(r.text).toContain("2 replies are waiting in your inbox");
    expect(r.text).toContain("Westerville, OH: fully searched.");
  });
  it("escapes salon names and reply text in the HTML", () => {
    const r = formatSummary(base, links);
    expect(r.html).toContain("Glow &lt;Studio&gt;");
    expect(r.html).not.toContain("<Studio>");
  });
  it("reads well on a quiet day", () => {
    const r = formatSummary({ ...base, replies: [], waitingReplies: 0, notes: [], tiers: { HOT: 0, WARM: 0, COLD: 0, DEAD: 0 } }, links);
    expect(r.subject).toBe("0 Hot leads · Mon, Dec 7");
    expect(r.text).toContain("No replies waiting.");
  });
});
