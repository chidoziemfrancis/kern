import Link from "next/link";
import { chapters } from "@/lib/chapters";
import { BASE } from "@/lib/site";

export default function Home() {
  return (
    <>
      <h1>How Does a Compiler Work?</h1>
      <ul>
        <li>How does it turn plain text into something it can understand?</li>
        <li>How does it know which part of a sum to do first?</li>
        <li>How does it find a mistake and point at the exact line?</li>
        <li>What does it remember about the names you declare?</li>
        <li>What does an optimizer change?</li>
        <li>Where does the final program come from?</li>
      </ul>
      <p>
        In short, how does a compiler <strong>work</strong>?
      </p>
      <p>
        We built a small one from scratch in Python in order to understand. It compiles MiniML, a
        language for describing a machine-learning task, into a Python program you can run.
      </p>

      <h1>Table of Contents</h1>
      <ul>
        {chapters.map(({ href, title }) => (
          <li key={href}>
            <Link href={href}>{title}</Link>
          </li>
        ))}
      </ul>

      <figure>
        <img
          src={`${BASE}/images/architecture.png`}
          width={1826}
          height={2492}
          alt="MiniML architecture: a source program passes through the lexer, parser, semantic analyser, intermediate code generator, optimizer and Python code generator, and the generated program is then run"
        />
        <figcaption>MiniML compiler architecture</figcaption>
      </figure>
    </>
  );
}
