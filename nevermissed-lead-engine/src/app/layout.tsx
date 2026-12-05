import type { Metadata, Viewport } from "next";
import { Toaster } from "sonner";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "NeverMissed Lead Engine", template: "%s · NeverMissed Lead Engine" },
  description: "Find salons, prove they miss calls, and run outreach for the NeverMissed AI Receptionist.",
  robots: { index: false, follow: false },
};
export const viewport: Viewport = { width: "device-width", initialScale: 1, themeColor: [{ media: "(prefers-color-scheme: light)", color: "#F5F2EC" }, { media: "(prefers-color-scheme: dark)", color: "#0E0E0C" }] };

const THEME_SCRIPT = `(function(){var r=document.documentElement,q=window.matchMedia("(prefers-color-scheme: dark)");function pref(){try{var p=localStorage.getItem("nm-theme");return p==="light"||p==="dark"?p:"system"}catch(e){return "system"}}function apply(){var p=pref();r.dataset.themePref=p;r.dataset.theme=(p==="dark"||(p==="system"&&q.matches))?"dark":"light"}apply();try{q.addEventListener("change",apply)}catch(e){q.addListener&&q.addListener(apply)}window.addEventListener("storage",function(e){if(e.key==="nm-theme")apply()})})();`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        {/* Apply the saved theme (Light / Dark / Auto) before first paint, and follow the device in Auto. */}
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
        {/* Same fonts as the NeverMissed marketing site. */}
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        {/* eslint-disable-next-line @next/next/no-page-custom-font */}
        <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@500;600;700&display=swap" />
      </head>
      <body className="min-h-screen font-sans">
        {children}
        <Toaster richColors position="top-center" closeButton />
      </body>
    </html>
  );
}
