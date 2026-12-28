import { Marked } from "marked";
import { codeToHtml, createCssVariablesTheme } from "shiki";
import { BASE } from "./site";

// Colours come from the --code-* variables in globals.css.
const theme = createCssVariablesTheme({ name: "site", variablePrefix: "--code-" });

const marked = new Marked({
  async: true,
  async walkTokens(token) {
    if (token.type === "code") {
      const html = await codeToHtml(token.text, { lang: token.lang || "text", theme });
      Object.assign(token, { type: "html", block: true, text: html });
    }
    // Links and images that start with "/" are pages and files of this site.
    if ((token.type === "link" || token.type === "image") && token.href.startsWith("/")) {
      token.href = BASE + token.href;
    }
  },
});

export async function renderMarkdown(text: string): Promise<string> {
  return marked.parse(text);
}
