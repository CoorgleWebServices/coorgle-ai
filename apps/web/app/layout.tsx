import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
 title: "Coorgle AI · Connected Agent Platform",
 description: "The open platform for connected AI agents. Connect models, agents, tools, workflows and knowledge.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
 return <html lang="en"><body>{children}</body></html>;
}
