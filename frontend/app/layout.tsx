import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PaperChart",
  description: "Turn scientific results into reproducible charts.",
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
