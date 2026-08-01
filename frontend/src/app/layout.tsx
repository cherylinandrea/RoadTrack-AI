import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "RoadTrack AI - Road Damage Management Platform",
  description: "AI-Powered Real-Time Road Damage Detection & Maintenance Platform",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
