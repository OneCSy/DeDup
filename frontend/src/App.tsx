import { useEffect, useState } from "react";

const MESSAGES = {
  checking: "Checking the back end…",
  ok: "The back end is running.",
  down: "Can’t reach the back end. Start it, then reload this page.",
};

export default function App() {
  const [state, setState] = useState<keyof typeof MESSAGES>("checking");

  useEffect(() => {
    fetch("/api/health")
      .then((response) => setState(response.ok ? "ok" : "down"))
      .catch(() => setState("down"));
  }, []);

  return (
    <main>
      <h1>Photo Manager</h1>
      <p role="status">{MESSAGES[state]}</p>
    </main>
  );
}
