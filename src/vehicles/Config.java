package vehicles;

import edenmod.api.ModApi;

import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.util.Properties;

/** vehicles.properties in the mod folder. */
final class Config {
    private Config() {}

    static boolean engineSounds, speedometer, hoverOverWater;
    static float hoverWaterOffset, seatAdjust;

    static File file() { File d = ModApi.modFolder(VehiclesMod.ID); return new File(d == null ? new File(".") : d, "vehicles.properties"); }

    static void load() {
        Properties p = new Properties();
        File f = file();
        if (f.isFile()) {
            try (InputStream in = new FileInputStream(f)) { p.load(in); }
            catch (Exception e) { ModApi.warn(VehiclesMod.ID, "could not read " + f + ": " + e); }
        }
        engineSounds = bool(p, "engineSounds", true);
        speedometer = bool(p, "speedometer", true);
        hoverOverWater = bool(p, "hoverOverWater", true);
        hoverWaterOffset = num(p, "hoverWaterOffset", -2f, -6f, 4f);
        seatAdjust = num(p, "seatHeightAdjust", 0f, -0.5f, 0.5f);
        tune(Types.ROVER, p, "rover", 24f, 0.8f, 0.75f);
        tune(Types.TRUCK, p, "truck", 16f, 0.5f, 0.5f);
        tune(Types.HOVER, p, "hover", 32f, 1.0f, 0.9f);
    }

    private static void tune(Types.Type t, Properties p, String k, float speed, float accel, float steer) {
        t.topSpeed = num(p, k + "TopSpeed", speed, 5f, 60f);
        t.accel = num(p, k + "Acceleration", accel, 0.1f, 3f);
        t.steer = num(p, k + "Steering", steer, 0.1f, 3f);
    }

    static float num(Properties p, String k, float def, float lo, float hi) {
        try { float v = Float.parseFloat(p.getProperty(k, "" + def).trim()); return Math.max(lo, Math.min(hi, v)); }
        catch (Exception e) { return def; }
    }

    static boolean bool(Properties p, String k, boolean def) {
        String v = p.getProperty(k);
        return v == null ? def : v.trim().equalsIgnoreCase("true") || v.trim().equals("1") || v.trim().equalsIgnoreCase("yes");
    }
}
