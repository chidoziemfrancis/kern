import Link from "next/link";

export default function NotFound() {
  return (
    <>
      <h1>Page not found</h1>
      <p>
        That page does not exist. The <Link href="/">overview</Link> lists every part.
      </p>
    </>
  );
}
