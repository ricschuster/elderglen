/**
 * The loading view (note 148). Its page and its look are in `index.html`, so it
 * shows before this script has loaded; these functions move its bar and end it.
 * They do nothing on a page without it (the layout page).
 */
const el = (id: string) => document.getElementById(id);

/** Fill the bar to `part`, from 0 to 1. It never goes back. */
let shown = 0;
export function bootProgress(part: number): void {
  shown = Math.max(shown, Math.min(1, part));
  const fill = el("boot-fill");
  if (fill) fill.style.width = `${Math.round(shown * 100)}%`;
}

/** The first screen is drawn: fade the loading view out and drop it. */
export function bootDone(): void {
  const boot = el("boot");
  if (!boot) return;
  boot.classList.add("done");
  setTimeout(() => boot.remove(), 300);
}

/** Say what went wrong, with Try again, and Play anyway when the game can go on. */
export function bootFailed(words: string, goOn?: () => void): void {
  const fail = (window as { bootFailed?: (words: string) => void }).bootFailed;
  if (!fail || !el("boot")) return goOn?.();
  fail(words);
  const go = el("boot-go");
  if (!go || !goOn) return;
  go.hidden = false;
  go.onclick = () => {
    go.hidden = true;
    goOn();
  };
}
