// The ElderFile Capacitor plugin (#1192). Browser safe; it only exists inside the installed
// Android app, so `appSave` is undefined everywhere else.
import { registerPlugin } from "@capacitor/core";
import type { AppSaveResult, SaveRoutes } from "../core/savefile";

interface ElderFilePlugin {
  save(o: { filename: string; text: string }): Promise<AppSaveResult>;
}

const ElderFile = registerPlugin<ElderFilePlugin>("ElderFile");

export const inApp =
  (
    globalThis as { Capacitor?: { isNativePlatform?: () => boolean } }
  ).Capacitor?.isNativePlatform?.() === true;

export const appSave: SaveRoutes["app"] = inApp
  ? (filename, text) => ElderFile.save({ filename, text })
  : undefined;
