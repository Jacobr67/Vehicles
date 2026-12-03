package vehicles;

import edenmod.api.EdenMod;
import edenmod.api.ModApi;

import java.io.File;

/**
 * Expedition Vehicles: Expedition Rover, Cargo Truck and Hover Bike, built in the Vehicles tab.
 * They are the game's own land vehicles (driving, storage, hangar charging and headlights are the game's) with their
 * own models, seats, handling and engine sounds. Needs Eden Mod Loader 0.9.0+ (loader API 4: onVehicleUpdate,
 * ModApi.addGameSounds).
 */
public final class VehiclesMod implements EdenMod {
    public static final String ID = "vehicles";
    static final String MIN_LOADER = "0.9.0";
    private static int errors;
    private static boolean seatsSet;

    public VehiclesMod() { ModApi.log(ID, "Expedition Vehicles loaded (loader " + ModApi.loaderVersion() + ")"); }

    @Override
    public void onDescriptorsLoaded() {
        Config.load();
        Types.scan();
        if (versionNumber(ModApi.loaderVersion()) < versionNumber(MIN_LOADER))
            ModApi.warn(ID, "needs Eden Mod Loader " + MIN_LOADER + " or newer (this is " + ModApi.loaderVersion() + ")");
        setSeats();
    }

    private static void setSeats() {
        boolean all = true;
        for (Types.Type t : Types.ALL) if (t.uid != 0 && !GameBridge.seatsByUid(t)) all = false;
        seatsSet = all;
    }

    /** Photo Mode (same author) sets this while its free camera is active: the readout then stays hidden. */
    static boolean photoMode() { return "1".equals(System.getProperty("edenmods.photomode.active")); }

    @Override
    public void onFrame() {
        try {
            if (!GameBridge.inWorld()) return;
            if (!seatsSet) setSeats();
            if (Config.engineSounds) loadSounds();
        } catch (Throwable t) { if (errors++ < 10) ModApi.error(ID, "frame", t); }
    }

    /** our engine banks go into free slots of the game's sound table, once, when the game's audio is up */
    private static void loadSounds() {
        File dir = ModApi.modFolder(ID);
        if (dir == null) return;
        for (Types.Type t : Types.ALL) {
            if (t.bank >= 0 || t.uid == 0 || t.soundTries >= 3) continue;
            t.soundTries++;
            File[] f = new File[4];
            for (int i = 0; i < 4; i++) f[i] = new File(dir, "sounds/" + t.sound + "-" + i + ".ogg");
            int first = ModApi.addGameSounds(ID, f);
            if (first >= 49) { t.bank = first - 49; ModApi.log(ID, t.name + " engine sounds in slots " + first + ".." + (first + 3)); }
            else if (t.soundTries >= 3) ModApi.warn(ID, t.name + ": engine sounds not loaded, it uses the game's rover sound");
        }
    }

    @Override
    public void onVehicleUpdate(Object vehicle, float dt) {
        try {
            if (!GameBridge.isLandVehicle(vehicle)) return;
            Types.Type t = Types.of(GameBridge.uidOf(vehicle));
            if (t == null) return;
            if (!ModApi.isOn(ID)) {                                   // switched off: behave like the standard rover
                GameBridge.tune(vehicle, 22f, 0.7f, 0.7f);
                GameBridge.soundBank(vehicle, 0);
                return;
            }
            GameBridge.tune(vehicle, t.topSpeed, t.accel, t.steer);
            GameBridge.seats(vehicle, t);
            GameBridge.soundBank(vehicle, Config.engineSounds && t.bank >= 0 ? t.bank : 0);
            if (t.hover && Config.hoverOverWater) GameBridge.floatOnWater(vehicle);
        } catch (Throwable e) { if (errors++ < 10) ModApi.error(ID, "vehicle update", e); }
    }

    @Override
    public void onFrameEnd() {
        try {
            if (!Config.speedometer || !ModApi.isOn(ID) || photoMode() || !GameBridge.hud()) return;
            Object v = GameBridge.playerVehicle();
            if (v == null) return;
            Types.Type t = Types.of(GameBridge.uidOf(v));
            Hud.draw(v, t == null ? null : t.name);
        } catch (Throwable e) { if (errors++ < 10) ModApi.error(ID, "draw", e); }
    }

    @Override
    public boolean onChatCommand(String cmd) {
        String c = cmd.trim().toLowerCase(java.util.Locale.ROOT);
        if (!c.equals("vehicles") && !c.startsWith("vehicles ")) return false;
        String arg = c.length() > 8 ? c.substring(8).trim() : "";
        if (arg.equals("reload")) {
            Config.load();
            setSeats();
            GameBridge.say("Expedition Vehicles: settings reloaded from " + Config.file());
        } else {
            StringBuilder b = new StringBuilder("Expedition Vehicles " + (ModApi.isOn(ID) ? "on" : "off") + ":");
            for (Types.Type t : Types.ALL)
                b.append(' ').append(t.name).append(t.uid == 0 ? " (missing)" : "").append(" top speed ").append(Math.round(t.topSpeed))
                        .append(t.bank >= 0 ? ", own engine sound;" : ", standard engine sound;");
            GameBridge.say(b + " /vehicles reload re-reads vehicles.properties");
            if (!ModApi.hookReady("vehicle")) GameBridge.say("Expedition Vehicles: loader hook 'vehicle' missing, handling and engine sounds are standard (needs loader 0.9.0+)");
        }
        return true;
    }

    static int versionNumber(String v) {
        try {
            String[] p = v.split("\\.");
            int n = 0;
            for (int i = 0; i < 3; i++) n = n * 100 + (i < p.length ? Integer.parseInt(p[i].replaceAll("\\D.*", "")) : 0);
            return n;
        } catch (Exception e) { return 0; }
    }
}
