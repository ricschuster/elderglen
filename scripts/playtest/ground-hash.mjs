// Hashes the painted ground of every outdoor map, to compare two versions of the painter
// (note 150). Prints one line a map and season: run it on both and diff the two.
// BASE_URL=http://localhost:5181/ node scripts/playtest/ground-hash.mjs > a.txt
// AHEAD=0 paints each map on arrival and not ahead. DAYS (default "2,86") are spring, winter.
// MAPS="farm,forest" takes only those.
import { launch, sleepMs } from "./lib.mjs";

const { b, p } = await launch({ fresh: true });
try {
  await sleepMs(2000);
  // The game's own painting ahead stays out of it.
  await p.evaluate(() => {
    window.__game.scene.getScene("farm").bakeAhead.step = () => {};
  });
  const ahead = process.env.AHEAD !== "0";
  for (const day of (process.env.DAYS || "2,86").split(",").map(Number)) {
    await p.evaluate((day) => {
      window.farmState({ day, minutes: 840, weather: "sunny" });
    }, day);
    await sleepMs(1500);
    const maps = await p.evaluate(async () => {
      const { mapFiles } = await import("/src/content/maps.ts");
      const farm = window.__game.scene.getScene("farm");
      return Object.keys(mapFiles).filter((m) => farm.bakeAhead.options(m));
    });
    const only = process.env.MAPS?.split(",");
    for (const map of maps.filter((m) => !only || only.includes(m))) {
      const line = await p.evaluate(
        async ([map, ahead]) => {
          const farm = window.__game.scene.getScene("farm");
          let took = 0;
          if (ahead) {
            const t = performance.now();
            while (farm.bakeAhead.go(map, performance.now() + 8) !== "done")
              await new Promise((r) => setTimeout(r));
            took = performance.now() - t;
          }
          const drawn = new Promise((r) => farm.events.once("create", r));
          farm.scene.restart({ map, entry: "door", x: 5, y: 5 });
          await drawn;
          const out = [];
          const { textures } = window.__game;
          const keys = textures
            .getTextureKeys()
            .filter((k) => k.startsWith("mapart-"))
            .sort((a, c) => a.slice(7) - c.slice(7));
          for (const key of keys) {
            const c = textures.get(key).getSourceImage();
            const { data } = c
              .getContext("2d")
              .getImageData(0, 0, c.width, c.height);
            const sum = await crypto.subtle.digest("SHA-1", data);
            out.push(
              [...new Uint8Array(sum).slice(0, 4)]
                .map((v) => v.toString(16).padStart(2, "0"))
                .join(""),
            );
          }
          return [out.join(" "), Math.round(took)];
        },
        [map, ahead],
      );
      console.log(`${day} ${map} ${line[0]}`);
      console.error(`${day} ${map} ${line[1]} ms`);
      await sleepMs(100);
    }
  }
} finally {
  await b.close();
}
