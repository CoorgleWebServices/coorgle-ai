import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Coorgle AI",
  description: "The open platform for connected AI agents.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body style={{ margin: 0, background: "#0b1020" }}>{children}</body></html>;
}
