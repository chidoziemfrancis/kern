import type { Metadata } from "next";
import Link from "next/link";
import Newsletter from "@/app/components/Newsletter";
import { REPO, TAGLINE, TITLE } from "@/lib/site";
import "@fontsource-variable/noto-sans";
import "@fontsource-variable/noto-sans/wght-italic.css";
import "@fontsource-variable/noto-sans-mono";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: `How Does a Compiler Work? | ${TITLE}`, template: `%s | ${TITLE}` },
  description: TAGLINE,
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="wrapper">
          <header>
            <p className="site-title">{TITLE}</p>
            <p>{TAGLINE}</p>
            <p>
              <Link href="/">Overview</Link>
            </p>
            <p>
              <a href={REPO}>View on GitHub (pull requests welcome)</a>
            </p>
            <Newsletter />
          </header>
          <main>{children}</main>
          <footer>
            <p>
              This project is maintained by{" "}
              <a href="https://github.com/chidoziemfrancis">chidoziemfrancis</a>
            </p>
            <p>
              <small>Hosted on GitHub Pages</small>
            </p>
          </footer>
        </div>
      </body>
    </html>
  );
}
