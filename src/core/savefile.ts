/**
 * Which way a save file leaves the game (#1192), and what the player is told. Android's
 * WebView ignores a download link, so the installed app asks Android where to put the
 * file. Free of Phaser and the DOM: the scene passes in the two routes.
 */

export interface SaveRoutes {
  /** The app's "save as" sheet; undefined in a browser and on the desktop. */
  app?: (filename: string, text: string) => Promise<AppSaveResult>;
  /** The browser's download. */
  download: (filename: string, text: string) => void;
}

/** `saved` is false when the player closed the sheet; a failure rejects. */
export interface AppSaveResult {
  saved: boolean;
  /** What the file is called, if Android says: the player may rename it. */
  name?: string;
}

/** Send the file out and give the line to show. */
export async function saveOut(
  routes: SaveRoutes,
  filename: string,
  text: string,
): Promise<string> {
  if (!routes.app) {
    routes.download(filename, text);
    return `Saved to the file ${filename}`;
  }
  try {
    const r = await routes.app(filename, text);
    return r.saved
      ? `Saved to the file ${r.name ?? filename}`
      : "Not saved: the save screen was closed.";
  } catch {
    return "Could not save the file.";
  }
}
