import { FormEvent, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [username, setUsername] = useState("meister_schloss");
  const [password, setPassword] = useState("Werkstatt123!");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await login(username, password);
      const redirectTo = (location.state as { from?: { pathname?: string } } | null)?.from?.pathname ?? "/";
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login fehlgeschlagen.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="login-shell">
      <div className="login-card">
        <div className="login-head">
          <span className="eyebrow">Lokales Werkstattportal</span>
          <h1>Tickets fuer Schlosserei und Elektrowerkstatt</h1>
          <p>Mit Rollen, Historie, Zeiterfassung und ausbaufaehiger Benachrichtigungsarchitektur.</p>
        </div>

        <form className="form-grid" onSubmit={handleSubmit}>
          <label>
            Benutzername
            <input value={username} onChange={(event) => setUsername(event.target.value)} required />
          </label>

          <label>
            Passwort
            <input type="password" value={password} onChange={(event) => setPassword(event.target.value)} required />
          </label>

          {error && <div className="error-box">{error}</div>}

          <button type="submit" className="button primary" disabled={submitting}>
            {submitting ? "Anmeldung laeuft..." : "Anmelden"}
          </button>
        </form>

        <div className="demo-box">
          <strong>Seed-Benutzer</strong>
          <p>`meister_schloss`, `leiter_schloss`, `mitarbeiter_schloss`, `bereich_schloss`</p>
          <p>`meister_elektro`, `leiter_elektro`, `mitarbeiter_elektro`, `bereich_elektro`</p>
          <p>Passwort fuer alle: `Werkstatt123!`</p>
        </div>
      </div>
    </div>
  );
}
