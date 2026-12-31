import PublicLayout from "../components/PublicLayout";
import { useFeatures } from "../lib/features";

export default function Privacy() {
  const features = useFeatures();
  return (
    <PublicLayout className="prose">
      <div data-testid="privacy">
        <h1>Privacy</h1>
        <p className="muted small">Last updated 31 December 2026. ScamShield is a student project run by one person, not a company.</p>

        <h2>Checking a message without an account</h2>
        <p>The text is analysed and the result is sent back to you. <b>Nothing is saved.</b> To stop abuse, your IP address is
          counted in the server's memory for up to a day (20 checks a minute, 300 a day) and is then forgotten.</p>

        <h2>Screenshots and the help page</h2>
        <p>A screenshot is read by a program that runs in your browser. <b>The picture never leaves your device</b>; only the
          text in the message box is sent to be checked. What you type into the complaint form on the help page is not sent or saved either.</p>

        <h2>If you create an account</h2>
        <ul>
          <li><b>Account:</b> your name, e-mail, a bcrypt hash of your password (never the password itself) and the date you signed up.</li>
          <li><b>Saved checks</b>, only when you press “Save to history”. Before saving, OTPs and codes near words like
            “OTP/PIN/password”, card and account fragments (like XX1234) and long numbers are replaced with •.
            Phone numbers, e-mail addresses, UPI IDs and links are kept, because you may want to look them up or report them.
            <b> Saved checks are deleted automatically after 90 days.</b></li>
          <li><b>Reports</b> you file: the number, UPI ID or link, a category and an optional note. Other users only see
            links and UPI IDs, with a count (“reported by N users, unverified”). Notes are never shown to others, and phone numbers are shown masked.</li>
        </ul>

        <h2>Your controls (Account page)</h2>
        <ul>
          <li><b>Download my data:</b> everything stored about your account as a JSON file.</li>
          <li><b>Delete all saved checks</b> at any time.</li>
          <li><b>Delete account:</b> removes your account, saved checks and reports straight away.</li>
          <li><b>Sign out everywhere</b> and <b>change password</b> invalidate every existing sign-in.</li>
        </ul>

        <h2>What is not done</h2>
        <ul>
          <li>No ads, no trackers, no analytics, and no selling or sharing of data.</li>
          <li>Messages are not used to train the model.</li>
        </ul>

        <h2>Other services that may receive data</h2>
        <ul>
          <li><b>Links (Google Safe Browsing):</b> {features?.safe_browsing === false
            ? "currently off. If it is switched on, "
            : "when this check is on, "}
            the address of a link you check is sent to Google to see whether it is a known dangerous site. The part
            after “?” or “#” is removed first, and the rest of your message is never sent.</li>
          <li><b>Password reset (Brevo):</b> {features?.password_reset === false
            ? "currently off, so if you forget your password you need to create a new account. If it is switched on, "
            : "when you ask for a reset link, "}
            your e-mail address and the message with the link are sent to Brevo, which delivers the e-mail.</li>
        </ul>

        <h2>Where it runs</h2>
        <p>The website is hosted on Vercel, the API on Render (free tier) and the database on MongoDB Atlas. These providers keep
          their own short-lived request logs, which include IP addresses. The browser stores your sign-in token in local storage.</p>

        <h2>Demo account</h2>
        <p>The demo account is shared by everyone who presses “Try the demo”. Do not paste anything personal there. It is reset
          automatically, and its reports never count towards real users' scores.</p>

        <p>Questions or removal requests: open an issue on the project's GitHub page (linked below).</p>
      </div>
    </PublicLayout>
  );
}
