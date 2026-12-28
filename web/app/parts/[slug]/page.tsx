import type { Metadata } from "next";
import Link from "next/link";
import { chapters, readChapter } from "@/lib/chapters";
import { renderMarkdown } from "@/lib/markdown";

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;

export function generateStaticParams() {
  return chapters.map(({ slug }) => ({ slug }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  return { title: chapters.find((c) => c.slug === slug)?.title };
}

export default async function Part({ params }: Props) {
  const { slug } = await params;
  const index = chapters.findIndex((c) => c.slug === slug);
  const text = readChapter(slug);
  const pager = <Pager index={index} />;

  return (
    <article>
      <h1>{chapters[index].title}</h1>
      {pager}
      {text ? (
        <>
          <div dangerouslySetInnerHTML={{ __html: await renderMarkdown(text) }} />
          {pager}
        </>
      ) : (
        <p>This part is not written yet.</p>
      )}
    </article>
  );
}

function Pager({ index }: { index: number }) {
  const previous = chapters[index - 1];
  const next = chapters[index + 1];
  return (
    <nav className="pager" aria-label="Previous and next part">
      {previous && (
        <Link className="previous" href={previous.href}>
          {previous.title}
        </Link>
      )}
      {next && (
        <Link className="next" href={next.href}>
          {next.title}
        </Link>
      )}
    </nav>
  );
}
