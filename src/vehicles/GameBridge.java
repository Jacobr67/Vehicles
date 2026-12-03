package vehicles;

import com.badlogic.gdx.math.Vector3;

/**
 * ALL use of the game's own (obfuscated) classes in one place. Names are for game build be41d0ea... and are
 * re-checked offline by tools/CheckRefs.java at build time.
 *
 *   c.eb   land vehicle (the rover c.da and the car c.ad extend it). Drive step eb.e(dt, ...) is hooked by loader 0.9.0.
 *          .cM top speed (rover 22)  .cN acceleration (0.7)  .cO steering (0.7)
 *          .cT engine-sound bank: the game plays sound slots 49..52 + cT (idle, low, mid, high) and pitches them by
 *              revs x cM / 35.  .cU engine running  .cV .cW .cX .cY playing loop ids (-1 = not playing)
 *   d.c    placed piece: .dr descriptor (.uid, .attachmentPos = seats, d.e)   c.be: .ak position  .al velocity (m/s)
 *          .ap on ground
 *   d.e    seat: (position in main-part space, angle, "drive" / "sit", pose (3 = drive, -1 = sit), seat index, part -1)
 *   d.g.b  descriptor registry: .a(uid)
 *   world.g.hauteurEau()  water reference height (the visible surface is about 2 m below it)
 *   u.Z    local player: .f_() vehicle or seat it uses (null on foot)
 */
final class GameBridge {
    private GameBridge() {}

    static boolean isLandVehicle(Object o) { return o instanceof net.osaris.alchemist.c.eb; }

    static int uidOf(Object vehicle) {
        net.osaris.alchemist.c.eb v = (net.osaris.alchemist.c.eb) vehicle;
        return v.dr == null ? 0 : v.dr.uid;
    }

    /** handling: top speed, acceleration, steering */
    static void tune(Object vehicle, float top, float accel, float steer) {
        net.osaris.alchemist.c.eb v = (net.osaris.alchemist.c.eb) vehicle;
        if (v.cM != top) v.cM = top;
        if (v.cN != accel) v.cN = accel;
        if (v.cO != steer) v.cO = steer;
    }

    /** switch the engine-sound bank, only while none of its loops play (else a loop would keep running) */
    static void soundBank(Object vehicle, int bank) {
        net.osaris.alchemist.c.eb v = (net.osaris.alchemist.c.eb) vehicle;
        if (v.cT == bank || v.cU) return;
        if (v.cV != -1L || v.cW != -1L || v.cX != -1L || v.cY != -1L) return;
        v.cT = bank;
    }

    /** our seats on the descriptor (shared by all vehicles of the type) */
    static void seats(Object vehicle, Types.Type t) {
        net.osaris.alchemist.c.eb v = (net.osaris.alchemist.c.eb) vehicle;
        if (v.dr != null && v.dr.attachmentPos == null) v.dr.attachmentPos = seatArray(t);
    }

    static boolean seatsByUid(Types.Type t) {
        if (t.uid == 0) return false;
        try {
            net.osaris.alchemist.descriptors.EventDescriptor d = net.osaris.alchemist.d.g.b == null ? null : net.osaris.alchemist.d.g.b.a(t.uid);
            if (d == null) return false;
            d.attachmentPos = seatArray(t);
            return true;
        } catch (Throwable e) { return false; }
    }

    private static net.osaris.alchemist.d.e[] seatArray(Types.Type t) {
        net.osaris.alchemist.d.e[] a = new net.osaris.alchemist.d.e[t.seats.length];
        for (int i = 0; i < a.length; i++) {
            float[] s = t.seats[i];
            a[i] = new net.osaris.alchemist.d.e(new Vector3(s[0], s[1] + Config.seatAdjust, s[2]), 0f,
                    i == 0 ? "drive" : "sit", i == 0 ? 3 : -1, i, -1);
        }
        return a;
    }

    /** hover bike: rides on the water surface instead of sinking */
    static void floatOnWater(Object vehicle) {
        net.osaris.alchemist.c.eb v = (net.osaris.alchemist.c.eb) vehicle;
        float surface = net.osaris.alchemist.world.g.hauteurEau() + Config.hoverWaterOffset;
        if (v.ak.y < surface) {
            v.ak.y = surface;
            if (v.al.y < 0f) v.al.y = 0f;
            v.ap = true;
        }
    }

    /** the land vehicle the local player is in, or null */
    static Object playerVehicle() {
        try {
            net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
            if (p == null || p.aZ) return null;
            Object v = p.f_();
            return v instanceof net.osaris.alchemist.c.eb ? v : null;
        } catch (Throwable t) { return null; }
    }

    static boolean inWorld() {
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        return net.osaris.alchemist.u.fT != null && p != null && !p.aZ;
    }

    static float speedKmh(Object vehicle) {
        net.osaris.alchemist.c.eb v = (net.osaris.alchemist.c.eb) vehicle;
        return (float) Math.sqrt(v.al.x * v.al.x + v.al.z * v.al.z) * 3.6f;
    }

    static boolean hud() { return net.osaris.alchemist.l.G; }

    static void say(String msg) {
        try {
            net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
            if (p != null && p.bY != null) p.bY.message(msg); else net.osaris.alchemist.i.g.e(msg);
        } catch (Throwable ignored) {}
    }
}
