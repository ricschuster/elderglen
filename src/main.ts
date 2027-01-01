import Phaser from "phaser";
import { DEBUG_TOOLS } from "./core/debugtools";
import { DialogueScene } from "./scenes/DialogueScene";
import { BedScene } from "./scenes/BedScene";
import { MendScene } from "./scenes/MendScene";
import { BootScene } from "./scenes/BootScene";
import { BinScene } from "./scenes/BinScene";
import { EndScene } from "./scenes/EndScene";
import { HeartEventScene } from "./scenes/HeartEventScene";
import { SummitScene } from "./scenes/SummitScene";
import { ShrineScene } from "./scenes/ShrineScene";
import { FarmScene } from "./scenes/FarmScene";
import { FestivalScene } from "./scenes/FestivalScene";
import { FairScene } from "./scenes/FairScene";
import { MarketScene } from "./scenes/MarketScene";
import { HallScene } from "./scenes/HallScene";
import { ProfessionScene } from "./scenes/ProfessionScene";
import { ReportScene } from "./scenes/ReportScene";
import { ShippingScene } from "./scenes/ShippingScene";
import { WitchTestScene } from "./scenes/WitchTestScene";
import { WitchWalkScene } from "./scenes/WitchWalkScene";
import { OptionsScene } from "./scenes/OptionsScene";
import { SavesScene } from "./scenes/SavesScene";
import { TitleScene } from "./scenes/TitleScene";
import { SlotsScene } from "./scenes/SlotsScene";
import { CreatorScene } from "./scenes/CreatorScene";
import { IntroScene } from "./scenes/IntroScene";
import { NameScene } from "./scenes/NameScene";
import { LobbyScene } from "./scenes/LobbyScene";
import { ShopScene } from "./scenes/ShopScene";
import { CatalogueScene } from "./scenes/CatalogueScene";
import { CarpenterScene } from "./scenes/CarpenterScene";
import { PondScene } from "./scenes/PondScene";
import { KeeperScene } from "./scenes/KeeperScene";
import { ChildAskScene } from "./scenes/ChildAskScene";
import { LedgerScene } from "./scenes/LedgerScene";
import { ProposalScene } from "./scenes/ProposalScene";
import { WeddingScene } from "./scenes/WeddingScene";
import { PlacementScene } from "./scenes/PlacementScene";
import { AnimalCardScene } from "./scenes/AnimalCardScene";
import { DebugScene } from "./scenes/DebugScene";
import { SkillsScene } from "./scenes/SkillsScene";
import { MenuScene } from "./scenes/MenuScene";
import { PackScene } from "./scenes/PackScene";
import { ExitScene } from "./scenes/ExitScene";
import { AnimalsScene, SocialScene, SpecialScene } from "./scenes/InfoTabs";
import { JournalScene } from "./scenes/JournalScene";
import { MapScene } from "./scenes/MapScene";
import { LiftScene } from "./scenes/LiftScene";
import { SmithScene } from "./scenes/SmithScene";
import { SmithyScene } from "./scenes/SmithyScene";
import { TrainerScene } from "./scenes/TrainerScene";
import { WallListScene } from "./scenes/WallListScene";
import { RingScene } from "./scenes/RingScene";
import { GlassScene } from "./scenes/GlassScene";
import { MirrorScene } from "./scenes/MirrorScene";
import { PackOfferScene } from "./scenes/PackOfferScene";
import { LostFoundScene } from "./scenes/LostFoundScene";
import { CraftingScene } from "./scenes/CraftingScene";
import { CookingScene } from "./scenes/CookingScene";
import { EquipmentScene } from "./scenes/EquipmentScene";
import { DresserScene } from "./scenes/DresserScene";
import { CakeScene } from "./scenes/CakeScene";
import { CaveChoiceScene } from "./scenes/CaveChoiceScene";
import { CartScene } from "./scenes/CartScene";
import { TailorScene } from "./scenes/TailorScene";
import { LoreScene } from "./scenes/LoreScene";
import { FishingScene } from "./scenes/FishingScene";
import { LanternBoxScene } from "./scenes/LanternBoxScene";
import { RunawayCartScene } from "./scenes/RunawayCartScene";
import { FurnaceScene } from "./scenes/FurnaceScene";
import { ChestScene } from "./scenes/ChestScene";
import { GalleryScene } from "./scenes/GalleryScene";
import { GreencoatScene } from "./scenes/GreencoatScene";
import { OrdersScene } from "./scenes/OrdersScene";
import { RequestsScene } from "./scenes/RequestsScene";
import { AchievementsScene } from "./scenes/AchievementsScene";
import { CollectionsScene } from "./scenes/CollectionsScene";
import { GuideScene } from "./scenes/GuideScene";
import { MailScene } from "./scenes/MailScene";
import { centreMenus, UI_SIZE_KEY, WORLD_ZOOM_KEY } from "./scenes/panel";
import { loadDeviceSettings } from "./scenes/storage";
import { installBackButton } from "./scenes/backbutton";
import { installTabGuard } from "./scenes/tabguard";
import { loadUiFont } from "./scenes/ui-kit";
import { bootFailed, bootProgress } from "./boot-screen";
import { audio } from "./audio/engine";
import { startDirector } from "./audio/director";

// Throwaway test scenes, opened first with ?scene=witch or ?scene=witchwalk.
const tests = { witch: WitchTestScene, witchwalk: WitchWalkScene };
const wanted = new URLSearchParams(location.search).get("scene");
const first =
  wanted && wanted in tests ? [tests[wanted as keyof typeof tests]] : [];

bootProgress(0.05);
// The pixel font loads before any text draws; a failed load keeps monospace (note 124).
loadUiFont()
  .then(() => {
    const game = new Phaser.Game({
      type: Phaser.AUTO,
      parent: "game",
      backgroundColor: "#2f4a35",
      pixelArt: true,
      // The canvas is the window (note 64). Menus draw in a centred 960 by 540 box.
      scale: {
        mode: Phaser.Scale.RESIZE,
        width: "100%",
        height: "100%",
      },
      scene: [
        // Loads the art sheets, then starts the next scene in this list.
        BootScene,
        ...first,
        TitleScene,
        SlotsScene,
        CreatorScene,
        IntroScene,
        OptionsScene,
        FarmScene,
        ShopScene,
        CarpenterScene,
        KeeperScene,
        LedgerScene,
        ProposalScene,
        WeddingScene,
        ChildAskScene,
        PlacementScene,
        PondScene,
        AnimalCardScene,
        CatalogueScene,
        LiftScene,
        SmithScene,
        SmithyScene,
        TrainerScene,
        WallListScene,
        LostFoundScene,
        FurnaceScene,
        ChestScene,
        GalleryScene,
        GreencoatScene,
        AchievementsScene,
        CollectionsScene,
        GuideScene,
        MailScene,
        OrdersScene,
        RequestsScene,
        CraftingScene,
        CookingScene,
        DresserScene,
        EquipmentScene,
        CakeScene,
        CaveChoiceScene,
        CartScene,
        TailorScene,
        LoreScene,
        FishingScene,
        LanternBoxScene,
        RunawayCartScene,
        HallScene,
        FestivalScene,
        FairScene,
        MarketScene,
        EndScene,
        SummitScene,
        ShrineScene,
        HeartEventScene,
        DialogueScene,
        ShippingScene,
        ReportScene,
        BinScene,
        BedScene,
        MendScene,
        RingScene,
        GlassScene,
        MirrorScene,
        PackOfferScene,
        SkillsScene,
        MenuScene,
        // Above the menu, whose Options tab opens it.
        SavesScene,
        JournalScene,
        PackScene,
        ExitScene,
        SocialScene,
        AnimalsScene,
        SpecialScene,
        MapScene,
        // Dev builds only: Vite drops the debug menu from `npm run build`.
        ...(DEBUG_TOOLS ? [DebugScene] : []),
        ProfessionScene,
        NameScene,
        LobbyScene,
        ...Object.values(tests).filter((t) => !first.includes(t)),
      ],
    });

    // The zoom and UI size settings are kept live in the registry, so a change in
    // Options shows at once and the farm reads them when it lays out.
    const settings = loadDeviceSettings();
    game.registry.set(WORLD_ZOOM_KEY, settings.worldZoom);
    game.registry.set(UI_SIZE_KEY, settings.uiSize);
    centreMenus(game, ["farm", "placement"]);
    // Sound (note 107): the volumes are device settings; the context starts on the first gesture.
    audio.applySettings(settings.audio);
    audio.attach();
    startDirector(game);
    if (DEBUG_TOOLS)
      (window as unknown as Record<string, unknown>).farmAudio = audio;
    installTabGuard(game);
    installBackButton(game);
  })
  .catch((e: unknown) => {
    console.error(e);
    bootFailed("The game could not start. Try again, or use another browser.");
  });
