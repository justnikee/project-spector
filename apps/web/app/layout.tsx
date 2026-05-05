import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Project Specter Command Center",
  description: "Operations dashboard for proactive intelligence missions.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
