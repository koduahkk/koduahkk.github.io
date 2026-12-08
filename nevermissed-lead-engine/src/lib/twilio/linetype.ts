/**
 * Phone line-type checks (Twilio Lookup v2, line_type_intelligence), cached
 * on the lead for 90 days. Used by the planner (to skip mobile numbers before
 * booking automated calls) and by the dialer (as a last check before dialing).
 */
import type { LineType } from "@prisma/client";
import { prisma } from "@/lib/db";
import { getTwilio, twilioCreds } from "@/lib/twilio/client";
import { mapLineType } from "@/lib/twilio/classify";

export const LOOKUP_TTL_DAYS = 90;

/** One lookup call. Returns null when the lookup itself fails (try again later). */
export type LineLookup = (e164: string) => Promise<LineType | null>;

/** A Twilio-backed lookup, or null when Twilio isn't configured. */
export async function twilioLineLookup(): Promise<LineLookup | null> {
  const c = await twilioCreds();
  if (!c.sid || !c.token) return null;
  const { client } = await getTwilio();
  return async (e164) => {
    try {
      const r = await client.lookups.v2.phoneNumbers(e164).fetch({ fields: "line_type_intelligence" });
      return mapLineType((r.lineTypeIntelligence as { type?: string } | null)?.type);
    } catch {
      return null;
    }
  };
}

/** Landlines, business VoIP lines and toll-free numbers may be auto-dialed; mobiles and unknowns are not. */
export const autoDialable = (t: LineType | null | undefined) => t === "LANDLINE" || t === "VOIP" || t === "TOLL_FREE";

/** The lead's line type, from cache or a fresh lookup (saved on the lead). */
export async function ensureLineType(
  lead: { id: string; phoneE164: string | null; lineType: LineType | null; lineTypeCheckedAt: Date | null },
  lookup: LineLookup,
): Promise<LineType | null> {
  const fresh = lead.lineType && lead.lineTypeCheckedAt && Date.now() - lead.lineTypeCheckedAt.getTime() < LOOKUP_TTL_DAYS * 86400_000;
  if (fresh) return lead.lineType;
  if (!lead.phoneE164) return null;
  const t = await lookup(lead.phoneE164);
  if (t) await prisma.lead.update({ where: { id: lead.id }, data: { lineType: t, lineTypeCheckedAt: new Date() } });
  return t;
}
