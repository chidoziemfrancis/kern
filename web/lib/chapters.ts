import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

// The order here is the order on the site. A chapter's text goes in
// content/<slug>.md; until that file exists its page says it is not written.
const CHAPTERS = [
  { slug: "introduction", title: "Introduction and the MiniML Language" },
  { slug: "lexer", title: "Turning Text into Tokens" },
  { slug: "grammar", title: "Writing Down the Grammar" },
  { slug: "parser", title: "Building the Syntax Tree" },
  { slug: "expressions", title: "Arithmetic and Precedence" },
  { slug: "semantic-analysis", title: "The Symbol Table and Semantic Checks" },
  { slug: "intermediate-code", title: "Intermediate Code" },
  { slug: "optimizer", title: "A Small Optimizer" },
  { slug: "code-generation", title: "Generating and Running Python" },
  { slug: "testing", title: "Testing the Compiler" },
  { slug: "where-to-go-next", title: "Where to Go Next" },
];

export type Chapter = { slug: string; title: string; href: string };

export const chapters: Chapter[] = CHAPTERS.map(({ slug, title }, i) => ({
  slug,
  title: `Part ${i + 1} - ${title}`,
  href: `/parts/${slug}/`,
}));

export function readChapter(slug: string): string | null {
  const file = join(process.cwd(), "content", `${slug}.md`);
  return existsSync(file) ? readFileSync(file, "utf8") : null;
}
