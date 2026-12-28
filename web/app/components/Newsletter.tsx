// Just the form: no email service wired up. Point its action at wherever you
// decide to handle submissions, or swap this for a client component with
// your own onSubmit.
export default function Newsletter() {
  return (
    <div className="newsletter">
      <p className="newsletter-title">Get new parts by email</p>
      <form method="post">
        <input type="email" name="email" placeholder="you@example.com" required />
        <button type="submit">Subscribe</button>
      </form>
    </div>
  );
}
