package vehicles;

import edenmod.api.ModApi;

/** The three vehicles: descriptor file, handling, seats (vehicle space, metres) and engine-sound bank. */
final class Types {
    private Types() {}

    static final class Type {
        final String file, name, sound;
        final float[][] seats;        // x, y, z of the seated player's origin (see SEAT_DRIVE / SEAT_SIT)
        final boolean hover;
        float topSpeed, accel, steer;  // set from vehicles.properties
        volatile int uid;              // asked from the loader, never hard-coded
        volatile int bank = -1;        // game engine-sound bank (first slot - 49), -1 = game default sound
        volatile int soundTries;

        Type(String file, String name, String sound, boolean hover, float[][] seats) {
            this.file = file; this.name = name; this.sound = sound; this.hover = hover; this.seats = seats;
        }
    }

    /**
     * The game puts a seated player's origin this far BELOW the seat cushion top (measured on the game's own rover:
     * cushion 0.98 m above the vehicle origin, driver seat 0.10, passenger 0.20; the camera is then 1.7 m above
     * the origin, about 0.8 m above the cushion). 1.0.0 put the origin ON the cushion, so you floated 0.9 m high.
     */
    static final float SEAT_DRIVE = 0.88f, SEAT_SIT = 0.78f;

    /** seats from the models' cushion tops (models/gen_models.py): driver first (drive pose), then passenger */
    private static float[][] seats(float[] driver, float[] passenger) {
        return new float[][]{{driver[0], driver[1] - SEAT_DRIVE, driver[2] + 0.10f}, {passenger[0], passenger[1] - SEAT_SIT, passenger[2] + 0.05f}};
    }

    // cushion tops: rover 0.54, truck 1.36 (1.1.0: cab floor lowered to 1.08, roof inside at 2.35), hover saddle 1.08
    static final Type ROVER = new Type("vehicles-rover", "Expedition Rover", "rover", false,
            seats(new float[]{0.48f, 0.54f, -0.05f}, new float[]{-0.48f, 0.54f, -0.15f}));
    static final Type TRUCK = new Type("vehicles-truck", "Cargo Truck", "truck", false,
            seats(new float[]{0.45f, 1.36f, 0.95f}, new float[]{-0.45f, 1.36f, 0.95f}));
    static final Type HOVER = new Type("vehicles-hover", "Hover Bike", "hover", true,
            seats(new float[]{0f, 1.08f, -0.20f}, new float[]{0f, 1.08f, -0.85f}));
    static final Type[] ALL = {ROVER, TRUCK, HOVER};

    static void scan() {
        for (Type t : ALL) {
            Integer u = ModApi.descriptorUid(VehiclesMod.ID, t.file);
            if (u == null) { ModApi.warn(VehiclesMod.ID, t.file + " was not added by the loader: no " + t.name); t.uid = 0; continue; }
            t.uid = u;
            ModApi.log(VehiclesMod.ID, t.name + " uid " + u);
        }
    }

    static Type of(int descriptorUid) {
        if (descriptorUid == 0) return null;
        for (Type t : ALL) if (t.uid == descriptorUid) return t;
        return null;
    }
}
