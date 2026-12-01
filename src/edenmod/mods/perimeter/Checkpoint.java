package edenmod.mods.perimeter;

import com.badlogic.gdx.math.Matrix4;
import com.badlogic.gdx.math.Vector3;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Perimeter 0.3.0 checkpoint pieces. Each piece is described by a Spec: how its moving parts animate (by model), its
 * collision lines for the fence collision guard (fixed, and only-while-closed), its aim box (piece-local, for the solid use /
 * deconstruct target) and its sounds. Usable pieces share the gates' state, use and animation code in PerimeterLogic
 * (OPEN / ANIM_ID per entity id, one toggle per use, mirrored into the part state that gets saved).
 */
final class Checkpoint {
    private Checkpoint() {}

    // animation types (per moving model)
    static final int ROT_Y_AWAY = 0, ROT_Z = 1, ROT_X_CLOSED = 2, TRANS = 3, SPIN_Y = 4, SINK = 5, LAMP = 6, TRANS_HIDE = 7,
            LAMP_ON = 8, LAMP_OFF = 9, SWEEP = 10, SPIN_ON = 11, ROT_X = 12,
            SCALE_UP = 13, TRANS_INV = 14, ROT_Y = 15, LOOP_X = 16, CLOCK_H = 17, CLOCK_M = 18,
            TICKER = 19, LIFT_OUT = 20, LOOP_Z = 21,
            BIFOLD_A = 22, BIFOLD_B = 23, SWEEP_ON = 24;

    static final class Spec {
        final String role;
        boolean usable = true;
        float dur = 1.5f;           // seconds closed -> open
        float auto;                 // > 0: closes again by itself after this many seconds open
        boolean snapBack;           // turnstiles: the closed state looks the same (120 degree symmetry), no animation back
        boolean away;               // swings away from the player who uses it
        int soundOpen = 14, soundClose = 14;
        float top = 1.2f;           // collision guard height
        float[] aim;                // x0, x1, y0, y1, z0, z1 (piece local; null = the game's own picking only)
        float[][] fixed = {};       // collision lines {x0, z0, x1, z1}, always
        float[][] closed = {};      // collision lines while closed
        float[][] opened = {};      // collision lines while open (airlock: the other door)
        boolean device;             // switchable device (light, siren, radar...): not a gate / barrier for panels and traffic lights
        final Map<Integer, float[]> anims = new HashMap<>();   // model part uid -> {type, a, b, c}
        Spec(String role) { this.role = role; }
        Spec anim(String model, float... t) { anims.put((model + " FBX").hashCode(), t); return this; }
    }

    static final String TICKER_TEXT = "WELCOME TO THE CHECKPOINT - HAVE YOUR ID READY - NO WEAPONS BEYOND THIS POINT - ";
    static final float TICKER_ADV = 0.08f / 7f * 6f;     // letter advance of the 5x7 block font at 0.08 m
    static final float WALK_SPEED = 1.2f;                 // moving walkway, m/s

    static final Map<String, Spec> SPECS = new HashMap<>();
    private static Spec add(String role) { Spec s = new Spec(role); SPECS.put(role, s); return s; }
    static {
        Spec s;
        s = add("flapgate"); s.dur = 0.6f; s.auto = 4f; s.top = 1.0f;
        s.aim = new float[]{-0.72f, 0.72f, 0f, 1.05f, -0.7f, 0.7f};
        s.fixed = new float[][]{{-0.62f, -0.7f, -0.62f, 0.7f}, {0.62f, -0.7f, 0.62f, 0.7f}};
        s.closed = new float[][]{{-0.52f, 0f, 0.52f, 0f}};
        s.anim("CpFlap", TRANS, -0.46f, 0f, 0f);

        s = add("paddlegate"); s.dur = 0.8f; s.auto = 4f; s.away = true; s.top = 1.6f;
        s.aim = new float[]{-0.73f, 0.73f, 0f, 1.6f, -0.6f, 0.6f};
        s.fixed = new float[][]{{-0.65f, -0.6f, -0.65f, 0.6f}, {0.65f, -0.6f, 0.65f, 0.6f}};
        s.closed = new float[][]{{-0.57f, 0f, 0.57f, 0f}};
        s.anim("CpPaddle", ROT_Y_AWAY, 90f);

        s = add("tripod"); s.dur = 0.8f; s.auto = 2.5f; s.snapBack = true; s.soundOpen = 4; s.soundClose = -1; s.top = 1.1f;
        s.aim = new float[]{-0.75f, 0.6f, 0f, 1.1f, -0.45f, 0.45f};
        s.fixed = new float[][]{{-0.6f, -0.45f, -0.6f, 0.45f}, {0.55f, -0.4f, 0.55f, 0.4f}};
        s.closed = new float[][]{{-0.4f, 0f, 0.45f, 0f}};
        s.anim("CpTripodArms", SPIN_Y, 120f);

        s = add("fullturnstile"); s.dur = 1.0f; s.auto = 3f; s.snapBack = true; s.soundOpen = 4; s.soundClose = -1; s.top = 2.4f;
        s.aim = new float[]{-1.0f, 1.0f, 0f, 2.4f, -0.85f, 0.85f};
        s.fixed = new float[][]{{-0.9f, -0.75f, -0.9f, 0.75f}, {0.9f, -0.75f, 0.9f, 0.75f}};
        s.closed = new float[][]{{-0.75f, 0f, 0.75f, 0f}};
        s.anim("CpFullRotor", SPIN_Y, 120f);

        s = add("detector"); s.usable = false; s.top = 2.45f;
        s.aim = new float[]{-0.7f, 0.7f, 0f, 2.45f, -0.3f, 0.3f};
        s.fixed = new float[][]{{-0.6f, -0.3f, -0.6f, 0.3f}, {0.6f, -0.3f, 0.6f, 0.3f}};
        s.anim("CpDetectorLamp", LAMP);

        s = add("boom"); s.dur = 2.5f; s.top = 1.2f;
        s.aim = new float[]{-0.55f, 5.25f, 0f, 1.1f, -0.3f, 0.3f};
        s.fixed = new float[][]{{-0.35f, 0f, -0.35f, 0f}, {5.2f, 0f, 5.2f, 0f}};
        s.closed = new float[][]{{-0.1f, 0f, 5.1f, 0f}};
        s.anim("CpBoomArm", ROT_Z, 85f);

        s = add("swingbarrier"); s.dur = 2.0f; s.away = true; s.top = 1.2f;
        s.aim = new float[]{-0.1f, 4.1f, 0f, 1.2f, -0.3f, 0.3f};
        s.fixed = new float[][]{{0f, 0f, 0f, 0f}, {4.0f, 0f, 4.0f, 0f}};
        s.closed = new float[][]{{0f, 0f, 3.95f, 0f}};
        s.anim("CpSwingArm", ROT_Y_AWAY, 90f);

        s = add("crashbeam"); s.dur = 3.0f; s.top = 3.0f;
        s.aim = new float[]{-2.6f, 2.6f, 0f, 3.0f, -0.3f, 0.3f};
        s.fixed = new float[][]{{-2.4f, 0f, -2.4f, 0f}, {2.4f, 0f, 2.4f, 0f}};
        s.closed = new float[][]{{-2.2f, 0f, 2.2f, 0f}};
        s.anim("CpCrashBeam", TRANS, 0f, 1.9f, 0f);

        s = add("bollards"); s.dur = 2.5f; s.top = 1.0f;
        s.aim = new float[]{-2.0f, 1.6f, 0f, 1.0f, -0.3f, 0.3f};
        s.fixed = new float[][]{{-1.9f, 0f, -1.9f, 0f}};
        s.closed = new float[][]{{-1.2f, 0f, -1.2f, 0f}, {0f, 0f, 0f, 0f}, {1.2f, 0f, 1.2f, 0f}};
        s.anim("CpBollard", SINK, -0.88f);

        s = add("blocker"); s.dur = 2.0f; s.top = 1.0f;
        s.aim = new float[]{-1.8f, 1.8f, 0f, 1.0f, -0.9f, 0.9f};
        s.closed = new float[][]{{-1.7f, 0.4f, 1.7f, 0.4f}};
        s.anim("CpBlockerPlate", ROT_X_CLOSED, -35f);

        s = add("spikestrip"); s.dur = 1.2f; s.top = 0f; s.soundOpen = 4; s.soundClose = 4;
        s.aim = new float[]{-0.4f, 2.5f, 0f, 0.35f, -0.35f, 0.35f};
        s.anim("CpSpikeStrip", TRANS_HIDE, 2.35f);

        // functional lights / signals (use = on / off). Real light: the game's own light part (uid 32) as a child, lit by its parent.
        s = add("trafficlight"); s.device = true; s.dur = 0.15f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.25f, 0.25f, 0f, 3.3f, -0.25f, 0.25f};
        s.anim("CpLensGreen", LAMP_ON).anim("CpLensRed", LAMP_OFF);
        s = add("streetlamp"); s.device = true; s.dur = 0.15f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.2f, 1.6f, 0f, 6.2f, -0.2f, 0.2f};
        s.anim("CpLampGlow", LAMP_ON);
        s = add("bollardlamp"); s.device = true; s.dur = 0.15f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.15f, 0.15f, 0f, 1.0f, -0.15f, 0.15f};
        s.anim("CpBollardGlow", LAMP_ON);
        s = add("floodlight"); s.device = true; s.dur = 0.15f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.7f, 0.7f, 0f, 6.6f, -0.4f, 0.4f};
        s.anim("CpFloodGlow", LAMP_ON);
        s = add("camera"); s.device = true; s.dur = 0.3f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.2f, 0.2f, 0f, 3.4f, -0.2f, 0.7f};
        s.anim("CpCameraHead", SWEEP, 45f).anim("CpCameraLed", LAMP_ON);
        s = add("beacon"); s.device = true; s.dur = 0.2f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.2f, 0.2f, 0f, 2.6f, -0.2f, 0.2f};
        s.anim("CpBeaconMirror", SPIN_ON, 540f).anim("CpBeaconGlow", LAMP_ON);

        // control panels: use = open / close the linked pieces (see panelUse)
        s = add("panel"); s.usable = false; s.top = 1.3f; s.aim = new float[]{-0.25f, 0.25f, 0f, 1.35f, -0.25f, 0.25f};
        s.fixed = new float[][]{{0f, 0f, 0f, 0f}};
        s = add("cardreader"); s.usable = false; s.top = 1.2f; s.aim = new float[]{-0.15f, 0.15f, 0f, 1.25f, -0.15f, 0.15f};
        s.fixed = new float[][]{{0f, 0f, 0f, 0f}};

        // static pieces (not usable)
        s = add("heightbar"); s.usable = false; s.top = 4.6f; s.fixed = new float[][]{{-3.2f, 0f, -3.2f, 0f}, {3.2f, 0f, 3.2f, 0f}};
        s = add("container"); s.usable = false; s.top = 2.6f;
        s.fixed = new float[][]{{-3.05f, -1.22f, 3.05f, -1.22f}, {-3.05f, 1.22f, 3.05f, 1.22f}, {-3.05f, -1.22f, -3.05f, 1.22f}, {3.05f, -1.22f, 3.05f, 1.22f}};
        s = add("queuepost"); s.usable = false; s.top = 1.0f; s.fixed = new float[][]{{-1.0f, 0f, 1.0f, 0f}};
        s = add("planter"); s.usable = false; s.top = 0.9f; s.fixed = new float[][]{{-0.9f, 0f, 0.9f, 0f}};
        s = add("flagpole"); s.usable = false; s.top = 6f; s.fixed = new float[][]{{0f, 0f, 0f, 0f}};
        s.anim("CpFlag", SWEEP, 8f);
        s = add("sawhorse"); s.usable = false; s.top = 1.0f; s.fixed = new float[][]{{-0.8f, 0f, 0.8f, 0f}};
        s = add("roadblock"); s.usable = false; s.top = 1.2f; s.fixed = new float[][]{{-1.0f, 0f, 1.0f, 0f}};
        s = add("hedgehog"); s.usable = false; s.top = 1.1f; s.fixed = new float[][]{{-0.7f, 0f, 0.7f, 0f}, {0f, -0.7f, 0f, 0.7f}};
        s = add("cone"); s.usable = false; s.top = 0.75f; s.aim = new float[]{-0.2f, 0.2f, 0f, 0.75f, -0.2f, 0.2f};
        s = add("booth"); s.usable = false; s.top = 2.8f; s.aim = new float[]{-1.2f, 1.2f, 0f, 2.85f, -1.1f, 1.1f};
        s.fixed = new float[][]{{-1.1f, -1.0f, 1.1f, -1.0f}, {-1.1f, -1.0f, -1.1f, 1.0f}, {1.1f, -1.0f, 1.1f, 1.0f}, {-1.1f, 1.0f, -0.1f, 1.0f}};

        // ---------------------------------------------------------------- 0.4.0
        s = add("shutter"); s.dur = 3.5f; s.top = 3.5f;
        s.aim = new float[]{-2.2f, 2.2f, 0f, 4.0f, -0.3f, 0.25f};
        s.fixed = new float[][]{{-2.1f, 0f, -2.1f, 0f}, {2.1f, 0f, 2.1f, 0f}};
        s.closed = new float[][]{{-2.0f, 0f, 2.0f, 0f}};
        s.anim("CpShutterCurtain", SCALE_UP);

        s = add("revolving"); s.dur = 1.2f; s.auto = 3f; s.snapBack = true; s.soundOpen = 4; s.soundClose = -1; s.top = 2.6f;
        s.aim = new float[]{-1.25f, 1.25f, 0f, 2.6f, -1.25f, 1.25f};
        s.fixed = new float[][]{{0.63f, 0.9f, 1.05f, 0.34f}, {1.05f, 0.34f, 1.05f, -0.34f}, {1.05f, -0.34f, 0.63f, -0.9f},
                {-0.63f, 0.9f, -1.05f, 0.34f}, {-1.05f, 0.34f, -1.05f, -0.34f}, {-1.05f, -0.34f, -0.63f, -0.9f}};
        s.closed = new float[][]{{-0.75f, 0f, 0.75f, 0f}};
        s.anim("CpRevolvingWings", SPIN_Y, 90f);

        s = add("airlock"); s.dur = 1.5f; s.top = 2.5f;
        s.aim = new float[]{-0.85f, 0.85f, 0f, 2.6f, -1.35f, 1.35f};
        s.fixed = new float[][]{{-0.8f, -1.3f, -0.8f, 1.3f}, {0.8f, -1.3f, 0.8f, 1.3f}, {-0.8f, 1.3f, -0.5f, 1.3f}, {0.5f, 1.3f, 0.8f, 1.3f},
                {-0.8f, -1.3f, -0.5f, -1.3f}, {0.5f, -1.3f, 0.8f, -1.3f}};
        s.closed = new float[][]{{-0.5f, -1.3f, 0.5f, -1.3f}};      // "closed" state = front door open, back door shut
        s.opened = new float[][]{{-0.5f, 1.3f, 0.5f, 1.3f}};        // "open" state = back door open, front door shut
        s.anim("CpAirlockDoorA", TRANS_INV, 0.95f).anim("CpAirlockDoorB", TRANS, 0.95f, 0f, 0f)
         .anim("CpAirlockLampA", LAMP_OFF).anim("CpAirlockLampRedA", LAMP_ON).anim("CpAirlockLampB", LAMP_ON).anim("CpAirlockLampRedB", LAMP_OFF);

        s = add("vault"); s.dur = 5f; s.top = 3.4f;
        s.aim = new float[]{-2.0f, 2.0f, 0f, 3.4f, -0.35f, 0.8f};
        s.fixed = new float[][]{{-2.0f, 0f, -1.25f, 0f}, {1.25f, 0f, 2.0f, 0f}};
        s.closed = new float[][]{{-1.25f, 0.4f, 1.25f, 0.4f}};
        s.anim("CpVaultDoor", ROT_Y, -100f);

        s = add("prisondoor"); s.dur = 1.5f; s.top = 2.5f; s.soundOpen = 6; s.soundClose = 6;
        s.aim = new float[]{-1.35f, 1.45f, 0f, 2.55f, -0.2f, 0.2f};
        s.fixed = new float[][]{{0.15f, 0f, 1.4f, 0f}, {-1.3f, 0f, -1.3f, 0f}};
        s.closed = new float[][]{{-1.25f, -0.07f, 0.15f, -0.07f}};
        s.anim("CpPrisonDoor", TRANS, 1.25f, 0f, 0f);

        s = add("xray"); s.device = true; s.dur = 0.3f; s.soundOpen = 4; s.soundClose = 4; s.top = 1.75f;
        s.aim = new float[]{-1.8f, 1.8f, 0f, 1.75f, -0.55f, 1.1f};
        s.fixed = new float[][]{{-1.8f, 0f, 1.8f, 0f}, {0.7f, 0.85f, 1.2f, 0.85f}};
        s.anim("CpXrayBag", LOOP_X, 3.0f, 0.5f).anim("CpXrayScreen", LAMP_ON);

        s = add("hatch"); s.dur = 1.2f; s.top = 0f;
        s.aim = new float[]{-0.6f, 0.6f, 0f, 0.12f, -0.6f, 0.6f};
        s.anim("CpHatchLid", ROT_X, -100f);

        s = add("carwash"); s.device = true; s.dur = 0.5f; s.soundOpen = 4; s.soundClose = 4; s.top = 3.8f;
        s.aim = new float[]{-2.5f, 2.5f, 0f, 3.8f, -0.4f, 0.4f};
        s.fixed = new float[][]{{-2.3f, 0f, -2.3f, 0f}, {2.3f, 0f, 2.3f, 0f}};
        s.anim("CpCarWashBrush", SPIN_ON, 200f);

        s = add("siren"); s.device = true; s.dur = 0.2f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.75f, 0.75f, 0f, 4.2f, -0.25f, 0.25f};
        s.anim("CpSirenMirror", SPIN_ON, 600f).anim("CpSirenGlow", LAMP_ON);

        s = add("radar"); s.device = true; s.dur = 0.5f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.7f, 0.7f, 0f, 7.5f, -0.7f, 0.7f};
        s.anim("CpRadarDish", SPIN_ON, 60f);

        s = add("handscanner"); s.usable = false; s.top = 1.2f; s.aim = new float[]{-0.17f, 0.17f, 0f, 1.27f, -0.16f, 0.16f};
        s.fixed = new float[][]{{0f, 0f, 0f, 0f}};

        s = add("bodyscanner"); s.usable = false; s.top = 2.35f;
        s.aim = new float[]{-0.9f, 0.9f, 0f, 2.4f, -0.9f, 0.9f};
        s.fixed = new float[][]{{0.37f, -0.65f, 0.75f, 0f}, {0.75f, 0f, 0.37f, 0.65f}, {-0.37f, -0.65f, -0.75f, 0f}, {-0.75f, 0f, -0.37f, 0.65f}};
        s.anim("CpBodyLamp", LAMP);

        float[][] post = {{0f, 0f, 0f, 0f}};
        for (String r : new String[]{"signstop", "signnoentry", "signstaff", "signheight", "signweight", "signmines", "bollardfixed",
                "ticketmachine", "parkingmachine", "pamast", "coffee", "filing", "infodesk"}) { s = add(r); s.usable = false; s.top = 2.0f; s.fixed = post; }
        s = add("glasscounter"); s.usable = false; s.top = 2.45f; s.fixed = new float[][]{{-1.0f, 0f, 1.0f, 0f}};
        s = add("weighbridge"); s.usable = false; s.top = 2.5f; s.aim = new float[]{-1.6f, 1.6f, 0f, 0.15f, -4.6f, 4.6f};
        s.fixed = new float[][]{{2.06f, 0f, 2.06f, 0f}};
        s = add("underscanner"); s.usable = false; s.top = 1.35f; s.aim = new float[]{-2.0f, 2.0f, 0f, 0.12f, -0.5f, 0.5f};
        s.fixed = new float[][]{{-1.9f, 0f, -1.9f, 0f}, {1.9f, 0f, 1.9f, 0f}};
        s = add("floorarrow"); s.usable = false; s.top = 0f; s.aim = new float[]{-0.45f, 0.45f, 0f, 0.05f, -0.6f, 0.9f};
        s = add("tyrestack"); s.usable = false; s.top = 1.0f; s.fixed = new float[][]{{-0.9f, 0f, 0.9f, 0f}};
        s = add("tollbooth"); s.usable = false; s.top = 2.6f; s.fixed = new float[][]{{0f, -2.4f, 0f, 2.4f}};
        s = add("bunker"); s.usable = false; s.top = 2.75f; s.aim = new float[]{-1.7f, 1.7f, 0f, 2.75f, -1.7f, 1.7f};
        s.fixed = new float[][]{{-1.5f, 1.5f, 1.5f, 1.5f}, {-1.5f, -1.5f, -1.5f, 1.5f}, {1.5f, -1.5f, 1.5f, 1.5f}, {-1.5f, -1.5f, -0.45f, -1.5f}, {0.45f, -1.5f, 1.5f, -1.5f}};
        s = add("mgnest"); s.usable = false; s.top = 0.9f; s.aim = new float[]{-1.55f, 1.55f, 0f, 0.9f, -1.55f, 1.55f};
        {
            java.util.List<float[]> ring = new java.util.ArrayList<>();
            for (int i = 0; i < 10; i++) {
                double a0 = Math.toRadians(-60 + 30 * i), a1 = Math.toRadians(-30 + 30 * i);
                ring.add(new float[]{1.3f * (float) Math.cos(a0), -1.3f * (float) Math.sin(a0), 1.3f * (float) Math.cos(a1), -1.3f * (float) Math.sin(a1)});
            }
            s.fixed = ring.toArray(new float[0][]);
        }
        s = add("camonet"); s.usable = false; s.top = 2.6f; s.aim = new float[]{-2.1f, 2.1f, 2.3f, 2.75f, -2.1f, 2.1f};
        s.fixed = new float[][]{{-2f, -2f, -2f, -2f}, {2f, -2f, 2f, -2f}, {-2f, 2f, -2f, 2f}, {2f, 2f, 2f, 2f}};
        s = add("cpcontainer"); s.usable = false; s.top = 2.6f; s.aim = new float[]{-3.1f, 3.1f, 0f, 2.65f, -1.25f, 1.25f};
        s.fixed = new float[][]{{-3.05f, 1.22f, 3.05f, 1.22f}, {-3.05f, -1.22f, -3.05f, 1.22f}, {3.05f, -1.22f, 3.05f, 1.22f}, {-3.05f, -1.22f, -0.7f, -1.22f}, {0.3f, -1.22f, 3.05f, -1.22f}};
        s = add("departureboard"); s.usable = false; s.top = 2.0f; s.fixed = new float[][]{{-1.4f, 0f, -1.4f, 0f}, {1.4f, 0f, 1.4f, 0f}};
        s = add("carousel"); s.usable = false; s.top = 0.7f; s.fixed = new float[][]{{-2.5f, 0f, 2.5f, 0f}};
        s = add("gatedesk"); s.usable = false; s.top = 1.1f; s.fixed = new float[][]{{-1.2f, 0f, 1.2f, 0f}};
        s = add("bench"); s.usable = false; s.top = 0.9f; s.fixed = new float[][]{{-1.0f, 0f, 1.0f, 0f}};
        s = add("lockers"); s.usable = false; s.top = 2.0f; s.fixed = new float[][]{{-0.9f, 0f, 0.9f, 0f}};
        s = add("customs"); s.usable = false; s.top = 1.0f; s.fixed = new float[][]{{-1.0f, 0f, 1.0f, 0f}};
        s = add("desk"); s.usable = false; s.top = 1.0f; s.fixed = new float[][]{{-0.8f, 0f, 0.8f, 0f}};
        s = add("escalator"); s.usable = false; s.top = 4.0f; s.aim = new float[]{-0.65f, 0.65f, 0f, 4.0f, -3.2f, 3.2f};
        s.fixed = new float[][]{{-0.6f, -3.2f, -0.6f, 3.2f}, {0.6f, -3.2f, 0.6f, 3.2f}};
        s = add("cabletray"); s.usable = false; s.top = 0f; s.aim = new float[]{-1.0f, 1.0f, 2.3f, 2.5f, 0f, 0.3f};
        s = add("extinguisher"); s.usable = false; s.top = 0f; s.aim = new float[]{-0.3f, 0.3f, 0.5f, 1.5f, 0f, 0.27f};
        s = add("firstaid"); s.usable = false; s.top = 0f; s.aim = new float[]{-0.42f, 0.42f, 0.6f, 1.65f, 0f, 0.32f};
        s = add("clock"); s.usable = false; s.top = 0f; s.aim = new float[]{-0.3f, 0.3f, 0f, 2.7f, -0.1f, 0.1f};
        s.anim("CpClockHour", CLOCK_H).anim("CpClockMinute", CLOCK_M);
        s = add("windsock"); s.usable = false; s.top = 5f; s.fixed = post;
        s.anim("CpWindsock", SWEEP, 25f);

        // ---------------------------------------------------------------- 0.5.0
        s = add("facegate"); s.dur = 0.6f; s.auto = 4f; s.top = 1.0f;
        s.aim = new float[]{-0.72f, 0.72f, 0f, 1.72f, -0.7f, 0.7f};
        s.fixed = new float[][]{{-0.62f, -0.7f, -0.62f, 0.7f}, {0.62f, -0.7f, 0.62f, 0.7f}};
        s.closed = new float[][]{{-0.52f, 0f, 0.52f, 0f}};
        s.anim("CpFlap", TRANS, -0.46f, 0f, 0f).anim("CpFaceScreenOk", LAMP_ON);

        s = add("removablebollards"); s.dur = 2.0f; s.top = 1.0f; s.soundOpen = 23; s.soundClose = 23;
        s.aim = new float[]{-1.75f, 1.75f, 0f, 1.1f, -0.2f, 0.2f};
        s.closed = new float[][]{{-1.5f, 0f, -1.5f, 0f}, {0f, 0f, 0f, 0f}, {1.5f, 0f, 1.5f, 0f}};
        s.anim("CpRemovableBollard", LIFT_OUT, 1.0f);

        s = add("pedbarrier"); s.dur = 1.2f; s.away = true; s.top = 1.0f;
        s.aim = new float[]{-0.12f, 1.75f, 0f, 1.1f, -0.15f, 0.15f};
        s.fixed = new float[][]{{0f, 0f, 0f, 0f}, {1.68f, 0f, 1.68f, 0f}};
        s.closed = new float[][]{{0f, 0f, 1.62f, 0f}};
        s.anim("CpPedArm", ROT_Y_AWAY, 90f);

        s = add("walkway"); s.device = true; s.dur = 0.4f; s.soundOpen = 4; s.soundClose = 4; s.top = 1.0f;
        s.aim = new float[]{-0.76f, 0.76f, 0f, 1.06f, -3.5f, 3.5f};
        s.fixed = new float[][]{{-0.7f, -3.3f, -0.7f, 3.3f}, {0.7f, -3.3f, 0.7f, 3.3f}};
        s.anim("CpWalkwaySlats", LOOP_Z, 0.4f, WALK_SPEED);

        // ---------------------------------------------------------------- 0.6.0
        s = add("ranchgate"); s.dur = 2.0f; s.away = true; s.top = 1.6f; s.soundOpen = 6; s.soundClose = 6;
        s.aim = new float[]{-2.0f, 2.0f, 0f, 1.7f, -0.2f, 0.2f};
        s.fixed = new float[][]{{-1.9f, 0f, -1.9f, 0f}, {1.9f, 0f, 1.9f, 0f}};
        s.closed = new float[][]{{-1.8f, 0f, 1.75f, 0f}};
        s.anim("CpRanchLeaf", ROT_Y_AWAY, 90f);
        s = add("chaingate"); s.dur = 1.2f; s.away = true; s.top = 2.0f; s.soundOpen = 6; s.soundClose = 6;
        s.aim = new float[]{-0.9f, 0.9f, 0f, 2.1f, -0.15f, 0.15f};
        s.fixed = new float[][]{{-0.82f, 0f, -0.82f, 0f}, {0.82f, 0f, 0.82f, 0f}};
        s.closed = new float[][]{{-0.75f, 0f, 0.72f, 0f}};
        s.anim("CpChainGateLeaf", ROT_Y_AWAY, 95f);
        s = add("orngate"); s.dur = 3.0f; s.away = true; s.top = 2.3f; s.soundOpen = 6; s.soundClose = 6;
        s.aim = new float[]{-2.25f, 2.25f, 0f, 2.6f, -0.3f, 0.3f};
        s.fixed = new float[][]{{-2.2f, 0f, -1.8f, 0f}, {1.8f, 0f, 2.2f, 0f}};
        s.closed = new float[][]{{-1.78f, 0f, 1.78f, 0f}};
        s.anim("CpOrnLeaf", ROT_Y_AWAY, 90f);
        s = add("bifold"); s.dur = 2.5f; s.top = 2.0f; s.soundOpen = 6; s.soundClose = 6;
        s.aim = new float[]{-2.6f, 2.6f, 0f, 2.2f, -0.15f, 0.15f};
        s.fixed = new float[][]{{-2.48f, 0f, -2.48f, 0f}, {2.48f, 0f, 2.48f, 0f}};
        s.closed = new float[][]{{-2.4f, 0f, 2.4f, 0f}};
        s.opened = new float[][]{{-2.4f, 0f, -2.4f, 1.2f}, {2.4f, 0f, 2.4f, 1.2f}};
        s.anim("CpBifoldA", BIFOLD_A, 1.2f).anim("CpBifoldB", BIFOLD_B, 1.2f);
        s = add("screendoors"); s.dur = 1.0f; s.top = 2.6f; s.soundOpen = 6; s.soundClose = 6;
        s.aim = new float[]{-2.05f, 2.05f, 0f, 2.6f, -0.15f, 0.15f};
        s.fixed = new float[][]{{-2.0f, 0f, -0.95f, 0f}, {0.95f, 0f, 2.0f, 0f}};
        s.closed = new float[][]{{-0.95f, 0f, 0.95f, 0f}};
        s.anim("CpScreenDoorL", TRANS, -0.9f, 0f, 0f).anim("CpScreenDoorR", TRANS, 0.9f, 0f, 0f);
        s = add("toilet"); s.dur = 0.8f; s.top = 2.3f; s.soundOpen = 6; s.soundClose = 6;
        s.aim = new float[]{-0.65f, 0.65f, 0f, 2.35f, -0.65f, 0.65f};
        s.fixed = new float[][]{{-0.6f, -0.6f, 0.6f, -0.6f}, {-0.6f, -0.6f, -0.6f, 0.6f}, {0.6f, -0.6f, 0.6f, 0.6f}};
        s.closed = new float[][]{{-0.42f, 0.58f, 0.42f, 0.58f}};
        s.anim("CpToiletDoor", ROT_Y, -100f);
        s = add("ticketbarrier"); s.dur = 2.5f; s.auto = 8f; s.top = 1.2f;
        s.aim = new float[]{-0.6f, 5.3f, 0f, 1.4f, -0.3f, 1.45f};
        s.fixed = new float[][]{{-0.35f, 0f, -0.35f, 0f}, {5.2f, 0f, 5.2f, 0f}, {-0.25f, 1.2f, -0.25f, 1.2f}};
        s.closed = new float[][]{{-0.1f, 0f, 5.1f, 0f}};
        s.anim("CpBoomArm", ROT_Z, 85f);
        s = add("searchtower"); s.device = true; s.dur = 0.3f; s.soundOpen = 4; s.soundClose = 4; s.top = 6.0f;
        s.aim = new float[]{-0.75f, 0.75f, 0f, 6.9f, -0.75f, 0.75f};
        s.fixed = new float[][]{{-0.6f, -0.6f, -0.6f, -0.6f}, {0.6f, -0.6f, 0.6f, -0.6f}, {-0.6f, 0.6f, -0.6f, 0.6f}, {0.6f, 0.6f, 0.6f, 0.6f}};
        s.anim("CpSearchHead", SWEEP, 70f).anim("CpSearchGlow", SWEEP_ON, 70f);
        s = add("floodtrailer"); s.device = true; s.dur = 0.15f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-1.5f, 2.3f, 0f, 6.0f, -0.9f, 0.9f};
        s.anim("CpFloodTrailerGlow", LAMP_ON);
        s = add("runwaylight"); s.device = true; s.dur = 0.15f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.12f, 0.12f, 0f, 0.45f, -0.12f, 0.12f};
        s.anim("CpRunwayGlow", LAMP_ON).anim("CpRunwayLens", LAMP_OFF);
        s = add("generator"); s.device = true; s.dur = 0.3f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.anim("CpGeneratorLamp", LAMP_ON);
        s = add("radiostation"); s.device = true; s.dur = 0.2f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.anim("CpRadioLamp", LAMP_ON);
        s = add("dome"); s.device = true; s.dur = 0.2f; s.soundOpen = 4; s.soundClose = 4; s.top = 0f;
        s.aim = new float[]{-0.15f, 0.15f, 0f, 3.0f, -0.15f, 0.55f};
        s.anim("CpDomeLed", LAMP_ON);
        for (String r : new String[]{"watchtower", "fueltank", "crates", "pallets", "ammocrates", "antennamast", "satdish", "barrel",
                "hydrant", "trafficmirror", "validator", "trolleys", "vending", "bins", "sosphone", "intercom", "concreteblocks"}) { s = add(r); s.usable = false; s.top = 0f; }
        s = add("helipad"); s.usable = false; s.top = 0f; s.aim = new float[]{-6.0f, 6.0f, 0f, 0.05f, -6.0f, 6.0f};
        s = add("delineator"); s.usable = false; s.top = 0f; s.aim = new float[]{-0.07f, 0.07f, 0f, 1.0f, -0.07f, 0.07f};

        Spec dep = SPECS.get("departureboard");
        for (char ch : TICKER_TEXT.toCharArray()) if (ch != ' ') dep.anim("CpGlyph" + (int) ch, TICKER, TICKER_TEXT.length() * TICKER_ADV, 0.3f, 1.38f);
    }

    static Spec spec(String r) { return r == null ? null : SPECS.get(r); }
    static boolean isProp(String r) { return r != null && SPECS.containsKey(r); }
    static boolean isPanel(String r) { return "panel".equals(r) || "cardreader".equals(r) || "handscanner".equals(r); }
    static boolean usable(String r) { Spec s = spec(r); return s != null && s.usable; }
    static boolean isStatic(String r) { Spec s = spec(r); return s != null && !s.usable; }
    static boolean away(String r) { Spec s = spec(r); return s != null && s.away; }
    static float dur(String r) { Spec s = spec(r); return s == null ? 1.5f : s.dur; }

    /** aim box of one of our pieces (checkpoint pieces, and speed bump sections which have no colliders) */
    static float[] aimBox(net.osaris.alchemist.d.c c, String r) {
        Spec s = spec(r);
        if (s != null) return s.aim;
        if ("section".equals(r)) return RUN_AIM.get(PerimeterLogic.fam(c));
        return null;
    }
    /** run families without colliders: aim boxes so they can be targeted / deconstructed */
    private static final Map<String, float[]> RUN_AIM = new HashMap<>();
    static {
        RUN_AIM.put("bump", new float[]{-1.0f, 1.0f, 0f, 0.12f, -0.32f, 0.32f});
        RUN_AIM.put("tape", new float[]{-1.0f, 1.0f, 0f, 1.0f, -0.06f, 0.06f});
        RUN_AIM.put("rumble", new float[]{-1.0f, 1.0f, 0f, 0.06f, -0.5f, 0.5f});
        RUN_AIM.put("platform", new float[]{-1.0f, 1.0f, 0f, 0.04f, -0.5f, 0.5f});
        RUN_AIM.put("line", new float[]{-1.0f, 1.0f, 0f, 0.04f, -0.12f, 0.12f});
    }

    // ------------------------------------------------------------------ animation of the moving parts
    static void matrix(net.osaris.alchemist.d.c c, String r, net.osaris.alchemist.e.a_K part, Matrix4 m) {
        Spec s = spec(r);
        if (s == null || part.h == null) return;
        float[] a = s.anims.get(part.h.partUid);
        if (a == null) return;
        float e = PerimeterLogic.swing(c);
        switch ((int) a[0]) {
            case ROT_Y_AWAY: {
                boolean right = part.h.angleY > 90f;
                float side = PerimeterLogic.side(c);
                float ang = e * a[1] * (right ? side : -side);
                if (ang != 0f) m.rotate(Vector3.Y, ang);
                break;
            }
            case ROT_Z: if (e > 0f) m.rotate(Vector3.Z, a[1] * e); break;
            case ROT_X_CLOSED:
                if (e >= 0.999f) m.translate(0f, -6f, 0f);              // flat: hidden in its pit (the base shows the plate); colliders gone
                else m.rotate(Vector3.X, a[1] * (1f - e));
                break;
            case TRANS_HIDE:                                                // rolls out of its reel; hidden while rolled up
                if (e < 0.02f) m.translate(0f, -4000f, 0f).scale(0.0001f, 0.0001f, 0.0001f);
                else m.translate(a[1] * (e - 1f), 0f, 0f);
                break;
            case TRANS: if (e > 0f) m.translate(a[1] * e, a[2] * e, a[3] * e); break;
            case SPIN_Y: if (e > 0f) m.rotate(Vector3.Y, a[1] * e); break;
            case SINK: if (e > 0f) m.translate(0f, a[1] * e + (e >= 0.999f ? -6f : 0f), 0f); break;   // fully down: colliders far below
            case LAMP_ON: if (e < 0.5f) m.translate(0f, -4000f, 0f).scale(0.0001f, 0.0001f, 0.0001f); break;
            case LAMP_OFF: if (e >= 0.5f) m.translate(0f, -4000f, 0f).scale(0.0001f, 0.0001f, 0.0001f); break;
            case ROT_X: if (e > 0f) m.rotate(Vector3.X, a[1] * e); break;
            case SWEEP: {                                                   // camera / flag: slow back and forth while on
                float t = (System.nanoTime() % 1_000_000_000_000L) / 1e9f;
                boolean always = "flagpole".equals(r) || "windsock".equals(r);
                float amp = always ? 1f : e;
                m.rotate(Vector3.Y, a[1] * amp * (float) Math.sin(t * ("flagpole".equals(r) ? 1.7 : "windsock".equals(r) ? 0.35 : 0.45) + (c.A % 7)));
                break;
            }
            case SPIN_ON: if (e > 0f) m.rotate(Vector3.Y, (a[1] * ((System.nanoTime() % 3_600_000_000_000L) / 1e9f)) % 360f); break;
            case SCALE_UP:                                                  // roller shutter: rolls up into its box (origin at the top)
                if (e >= 0.999f) m.translate(0f, -4000f, 0f).scale(0.0001f, 0.0001f, 0.0001f);
                else if (e > 0f) m.scale(1f, Math.max(0.03f, 1f - e), 1f);
                break;
            case TRANS_INV: if (e < 1f) m.translate(a[1] * (1f - e), 0f, 0f); break;
            case ROT_Y: if (e > 0f) m.rotate(Vector3.Y, a[1] * e); break;
            case BIFOLD_A: case BIFOLD_B: {                                 // bi-folding gate: leaf A turns on its hinge, leaf B follows its end and folds back
                if (e <= 0f) break;
                float phi = -90f * e * (part.h.angleY > 90f ? -1f : 1f);
                if ((int) a[0] == BIFOLD_A) { m.rotate(Vector3.Y, phi); break; }
                double pr = Math.toRadians(phi); float w = a[1];
                m.translate(w * (float) Math.cos(pr) - w, 0f, -w * (float) Math.sin(pr));
                m.rotate(Vector3.Y, -phi);
                break;
            }
            case SWEEP_ON: {                                                // searchlight beam: sweeps with the head, hidden while off
                if (e < 0.5f) { m.translate(0f, -4000f, 0f).scale(0.0001f, 0.0001f, 0.0001f); break; }
                float t = (System.nanoTime() % 1_000_000_000_000L) / 1e9f;
                m.rotate(Vector3.Y, a[1] * e * (float) Math.sin(t * 0.45 + (c.A % 7)));
                break;
            }
            case LOOP_X:                                                    // conveyor item: rides along +X while on
                if (e > 0.5f) m.translate((((System.nanoTime() % 3_600_000_000_000L) / 1e9f) * a[2] + (c.A % 5)) % a[1], 0f, 0f);
                break;
            case TICKER: {                                                  // departure board: letters scroll right to left, shown inside the window
                float L = a[1], off = part.h.offsetX;
                float t = (System.nanoTime() % 3_600_000_000_000L) / 1e9f;
                float pos = (((off + L / 2f - t * a[2]) % L) + L) % L - L / 2f;
                if (Math.abs(pos) > a[3]) m.translate(0f, -4000f, 0f).scale(0.0001f, 0.0001f, 0.0001f);
                else m.translate(pos - off, 0f, 0f);
                break;
            }
            case LIFT_OUT:                                                  // removable bollard: lifted out of its socket, then put away
                if (e >= 0.6f) m.translate(0f, -4000f, 0f).scale(0.0001f, 0.0001f, 0.0001f);
                else if (e > 0f) m.translate(0f, a[1] * e / 0.6f, 0f);
                break;
            case LOOP_Z:                                                    // walkway pallets: slide along +Z while on (seamless, one pallet pitch)
                if (e > 0.5f) m.translate(0f, 0f, ((System.nanoTime() % 3_600_000_000_000L) / 1e9f * a[2]) % a[1]);
                break;
            case CLOCK_H: case CLOCK_M: {
                java.time.LocalTime t = java.time.LocalTime.now();
                float min = t.getMinute() + t.getSecond() / 60f;
                float deg = (int) a[0] == CLOCK_H ? (t.getHour() % 12) * 30f + min * 0.5f : min * 6f;
                m.rotate(Vector3.Z, -deg);
                break;
            }
            case LAMP:
                if (!alarm(c)) m.translate(0f, -4000f, 0f).scale(0.0001f, 0.0001f, 0.0001f);
                break;
            default: break;
        }
    }

    // ------------------------------------------------------------------ per frame
    static void frame() {
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        if (p == null || p.aZ || !edenmod.api.ModApi.isOn(PerimeterMod.ID)) { stopSirens(); return; }
        List<net.osaris.alchemist.d.c> near = PerimeterLogic.near(p.ak.x, p.ak.z, 40f);
        detectors(near, p);
        trafficLights(near);
        sirens(near, p);
        walkways(near, p);
        floors(near, p);
        if (pairPanel != null && (System.nanoTime() - pairUntil > 0 || pairPanel.aZ)) {
            pairPanel = null;
            PerimeterLogic.say("Control panel pairing finished");
        }
    }

    /** a switched-on moving walkway carries the player standing on it along its local +Z */
    private static long lastWalk;
    private static void walkways(List<net.osaris.alchemist.d.c> near, net.osaris.alchemist.c.x p) {
        long now = System.nanoTime();
        float dt = lastWalk == 0 ? 0f : Math.min(0.1f, (now - lastWalk) / 1e9f);
        lastWalk = now;
        if (dt <= 0f) return;
        for (net.osaris.alchemist.d.c c : near) {
            if (!"walkway".equals(PerimeterLogic.role(c)) || !PerimeterLogic.isOpen(c)) continue;
            float[] l = PerimeterLogic.local(c, p.ak.x - c.ak.x, p.ak.z - c.ak.z);
            if (Math.abs(l[0]) > 0.6f || Math.abs(l[1]) > 3.0f || p.ak.y < c.ak.y - 0.4f || p.ak.y > c.ak.y + 0.9f) continue;
            float wx = PerimeterLogic.local(c, 1f, 0f)[1], wz = PerimeterLogic.local(c, 0f, 1f)[1];   // local +Z in world space
            p.ak.x += wx * WALK_SPEED * dt;
            p.ak.z += wz * WALK_SPEED * dt;
            return;
        }
    }


    /**
     * Walkable surfaces. Our custom models only collide through a few hand-placed collider points (a mesh-wide
     * vertex collider would fill doorways and rooms), so nothing holds the player up on a raised floor and you fall
     * through to the ground or floor below. For the walk-on pieces the mod holds the player on the surface each frame
     * (height from the piece's own shape, sloped for the escalator) and marks them as standing on the ground.
     */
    static float surface(net.osaris.alchemist.d.c c, String r, float lx, float lz) {
        float ax = Math.abs(lx), az = Math.abs(lz);
        switch (r == null ? "" : r) {
            case "escalator":
                if (ax > 0.62f || az > 3.2f) return Float.NaN;
                if (lz <= -2.6f) return 0.02f;
                if (lz >= 2.6f) return 3.02f;
                return (lz + 2.6f) / 5.2f * 3.0f;
            case "walkway": return ax > 0.66f || az > 3.5f ? Float.NaN : 0.1f;
            case "weighbridge":
                if (ax > 1.5f || az > 4.6f) return Float.NaN;
                return az <= 4.0f ? 0.12f : 0.12f * (4.6f - az) / 0.6f;
            case "helipad": return lx * lx + lz * lz > 36f ? Float.NaN : 0.04f;
            case "section": return "platform".equals(PerimeterLogic.fam(c)) && ax <= 1.0f && az <= 0.5f ? 0.05f : Float.NaN;
            default: return Float.NaN;
        }
    }
    private static boolean onFloor;
    private static void floors(List<net.osaris.alchemist.d.c> near, net.osaris.alchemist.c.x p) {
        boolean was = onFloor; onFloor = false;
        if (p.al != null && p.al.y > 0.5f) return;                              // jumping up: let them
        float best = Float.NaN;
        for (net.osaris.alchemist.d.c c : near) {
            String r = PerimeterLogic.role(c);
            if (r == null) continue;
            if (Math.abs(c.ak.x - p.ak.x) > 7f || Math.abs(c.ak.z - p.ak.z) > 7f) continue;
            float[] l = PerimeterLogic.local(c, p.ak.x - c.ak.x, p.ak.z - c.ak.z);
            float h = surface(c, r, l[0], l[1]);
            if (Float.isNaN(h)) continue;
            float fy = c.ak.y + h;
            float d = p.ak.y - fy;                                              // + = above the surface
            if (d > (was ? 0.4f : 0.08f) || d < -0.75f) continue;               // walking down a slope: stay glued
            if (Float.isNaN(best) || fy > best) best = fy;
        }
        if (Float.isNaN(best)) return;
        p.ak.y = best;
        if (p.al != null && p.al.y < 0f) p.al.y = 0f;
        p.ap = true;
        onFloor = true;
    }

    /** a switched-on siren plays Perimeter's own looping wail (sounds/siren.ogg, synthesized, no samples) as a positional
     *  sound: louder the closer you are, panned left/right from where you look, fades out towards 40 m, stops when it is
     *  switched off, removed, out of range, or the game's sound is off. Falls back to the game's alarm sound if the file is missing. */
    private static final Map<Long, Long> SIREN = new HashMap<>();      // piece id -> loop id (or fallback timestamp)
    private static com.badlogic.gdx.audio.Sound sirenSnd;
    private static boolean sirenTried;
    static final float SIREN_VOL = 0.9f, SIREN_RANGE = 40f;
    private static com.badlogic.gdx.audio.Sound sirenSound() {
        if (sirenTried) return sirenSnd;
        sirenTried = true;
        try {
            java.io.File dir = edenmod.api.ModApi.modFolder(PerimeterMod.ID);
            java.io.File f = dir == null ? null : new java.io.File(dir, "sounds/siren.ogg");
            if (f != null && f.isFile() && com.badlogic.gdx.Gdx.audio != null)
                sirenSnd = com.badlogic.gdx.Gdx.audio.newSound(com.badlogic.gdx.Gdx.files.absolute(f.getAbsolutePath()));
            else edenmod.api.ModApi.warn(PerimeterMod.ID, "siren sound not found (" + f + "), using the game's alarm sound");
        } catch (Throwable t) {
            edenmod.api.ModApi.warn(PerimeterMod.ID, "could not load the siren sound: " + t);
        }
        return sirenSnd;
    }
    static void stopSirens() {
        if (SIREN.isEmpty()) return;
        if (sirenSnd != null) for (Long id : SIREN.values()) try { sirenSnd.stop(id); } catch (Throwable ignored) {}
        SIREN.clear();
    }
    private static void sirens(List<net.osaris.alchemist.d.c> near, net.osaris.alchemist.c.x p) {
        com.badlogic.gdx.audio.Sound snd = sirenSound();
        boolean soundOn = net.osaris.alchemist.aj.A;
        long now = System.nanoTime();
        java.util.Set<Long> keep = new java.util.HashSet<>();
        com.badlogic.gdx.graphics.PerspectiveCamera cam = net.osaris.alchemist.l.e;
        int playing = 0;
        if (soundOn) for (net.osaris.alchemist.d.c c : near) {
            if (c.aZ || !"siren".equals(PerimeterLogic.role(c)) || !PerimeterLogic.isOpen(c)) continue;
            float dx = c.ak.x - p.ak.x, dy = c.ak.y + 1.5f - (p.ak.y + 1.6f), dz = c.ak.z - p.ak.z;
            float d = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
            if (d > SIREN_RANGE || playing >= 6) continue;
            if (snd == null) {                                              // fallback: the game's alarm sound, repeated
                Long t = SIREN.get(c.A);
                keep.add(c.A);
                if (t != null && now - t < 1_700_000_000L) continue;
                SIREN.put(c.A, now);
                PerimeterLogic.sound(93, c, 1.0f);
                continue;
            }
            float vol = SIREN_VOL * net.osaris.alchemist.aj.a * (float) Math.exp(-d * 0.045f)
                    * Math.min(1f, Math.max(0f, (SIREN_RANGE - d) / 10f));   // fade out over the last 10 m
            float pan = 0f;
            if (cam != null && d > 0.5f) {                                  // camera right = direction x up (horizontal)
                float rx = -cam.direction.z, rz = cam.direction.x, rl = (float) Math.hypot(rx, rz);
                if (rl > 1e-4f) pan = Math.max(-0.8f, Math.min(0.8f, (dx * rx + dz * rz) / (rl * Math.max(0.5f, (float) Math.hypot(dx, dz)))));
            }
            Long id = SIREN.get(c.A);
            try {
                if (id == null) {
                    long l = snd.loop(vol, 1f, pan);
                    if (l == -1L) continue;                                 // no free voice
                    id = l;
                    SIREN.put(c.A, id);
                } else snd.setPan(id, pan, vol);
            } catch (Throwable t) { continue; }
            keep.add(c.A);
            playing++;
        }
        for (java.util.Iterator<Map.Entry<Long, Long>> it = SIREN.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<Long, Long> e = it.next();
            if (keep.contains(e.getKey())) continue;
            if (snd != null) try { snd.stop(e.getValue()); } catch (Throwable ignored) {}
            it.remove();
        }
    }

    /** a traffic light follows the nearest barrier / gate within 15 m: green while it is open, red while closed */
    private static void trafficLights(List<net.osaris.alchemist.d.c> near) {
        for (net.osaris.alchemist.d.c t : near) {
            if (!"trafficlight".equals(PerimeterLogic.role(t))) continue;
            net.osaris.alchemist.d.c best = null;
            float bd = 15f;
            for (net.osaris.alchemist.d.c c : near) {
                String r = PerimeterLogic.role(c);
                if (c == t || !barrier(r)) continue;
                float d = (float) Math.hypot(c.ak.x - t.ak.x, c.ak.z - t.ak.z);
                if (d < bd) { bd = d; best = c; }
            }
            if (best != null) {
                boolean o = PerimeterLogic.isOpen(best);
                if (PerimeterLogic.isOpen(t) != o) PerimeterLogic.setOpen(t, "trafficlight", o, null);
            }
        }
    }

    /** pieces a control panel / traffic light can work with: gates and barriers, not lights */
    static boolean barrier(String r) {
        if (PerimeterLogic.isGate(r)) return true;
        Spec s = spec(r);
        return s != null && s.usable && !s.device;
    }
    static boolean controllable(String r) { return PerimeterLogic.stateful(r) && !"trafficlight".equals(r); }

    // ------------------------------------------------------------------ control panels (remote open / close)
    // Use a panel: every piece linked to it opens (or, if all are open, closes). A panel without links links itself to the
    // nearest gate / barrier within 30 m on its first use. Shift + use a panel = pairing mode for 30 s: each gate, barrier,
    // light or camera you use in that time is linked to (or unlinked from) that panel instead of switching. Links are kept
    // in C:\EdenMods\data\perimeter-links.txt by position (so they survive saving / loading; moving a piece breaks its link).
    private static net.osaris.alchemist.d.c pairPanel;
    private static long pairUntil;
    private static Map<String, java.util.LinkedHashSet<String>> links;

    static void panelUse(net.osaris.alchemist.d.c panel) {
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        if (p == null) return;
        if (PerimeterLogic.shiftDownPublic()) {
            if (pairPanel == panel) { pairPanel = null; PerimeterLogic.say("Control panel pairing finished"); return; }
            pairPanel = panel; pairUntil = System.nanoTime() + 30_000_000_000L;
            PerimeterLogic.say("Pairing: use gates, barriers, lights or cameras to link / unlink them to this panel (30 s). Shift + use the panel again to finish.");
            PerimeterLogic.sound(87, panel, 0.6f);
            return;
        }
        java.util.Set<String> ls = linksOf(panel);
        List<net.osaris.alchemist.d.c> all = PerimeterLogic.near(panel.ak.x, panel.ak.z, 60f);
        if (ls.isEmpty()) {
            net.osaris.alchemist.d.c best = null;
            float bd = 30f;
            for (net.osaris.alchemist.d.c c : all) {
                if (!barrier(PerimeterLogic.role(c))) continue;
                float d = (float) Math.hypot(c.ak.x - panel.ak.x, c.ak.z - panel.ak.z);
                if (d < bd) { bd = d; best = c; }
            }
            if (best == null) { PerimeterLogic.say("No gate or barrier within 30 m. Shift + use the panel to pair pieces by hand."); return; }
            ls.add(key(best));
            saveLinks();
            PerimeterLogic.say(String.format(java.util.Locale.ROOT, "Panel linked to the nearest %s (%.0f m). Shift + use the panel to pair more.", name(best), bd));
        }
        List<net.osaris.alchemist.d.c> targets = new java.util.ArrayList<>();
        for (net.osaris.alchemist.d.c c : all) if (controllable(PerimeterLogic.role(c)) && ls.contains(key(c))) targets.add(c);
        if (targets.isEmpty()) { PerimeterLogic.say("The pieces linked to this panel are gone or out of range"); return; }
        boolean anyClosed = false;
        for (net.osaris.alchemist.d.c c : targets) if (!PerimeterLogic.isOpen(c)) anyClosed = true;
        for (net.osaris.alchemist.d.c c : targets) PerimeterLogic.setOpen(c, PerimeterLogic.role(c), anyClosed, p);
        PerimeterLogic.sound(87, panel, 0.6f);
    }

    /** in pairing mode: link / unlink the used piece; true = consumed (no toggle) */
    static boolean pairingUse(net.osaris.alchemist.d.c c) {
        if (pairPanel == null || pairPanel.aZ || !controllable(PerimeterLogic.role(c))) return false;
        java.util.Set<String> ls = linksOf(pairPanel);
        String k = key(c);
        boolean added = ls.add(k);
        if (!added) ls.remove(k);
        saveLinks();
        pairUntil = System.nanoTime() + 30_000_000_000L;
        PerimeterLogic.say((added ? "Linked " : "Unlinked ") + name(c) + " (" + ls.size() + " linked to this panel)");
        PerimeterLogic.sound(added ? 87 : 4, c, 0.6f);
        return true;
    }

    private static String name(net.osaris.alchemist.d.c c) {
        try { return c.dr.getName(); } catch (Throwable t) { return "piece"; }
    }
    static String key(net.osaris.alchemist.d.c c) {
        return String.format(java.util.Locale.ROOT, "%.1f %.1f %.1f", c.ak.x, c.ak.y, c.ak.z);
    }
    private static java.util.Set<String> linksOf(net.osaris.alchemist.d.c panel) {
        if (links == null) loadLinks();
        return links.computeIfAbsent(key(panel), k -> new java.util.LinkedHashSet<>());
    }
    private static java.io.File linkFile() {
        java.io.File mod = edenmod.api.ModApi.modFolder(PerimeterMod.ID);
        java.io.File root = mod != null && mod.getParentFile() != null && mod.getParentFile().getParentFile() != null ? mod.getParentFile().getParentFile() : new java.io.File(".");
        return new java.io.File(new java.io.File(root, "data"), "perimeter-links.txt");
    }
    private static void loadLinks() {
        links = new HashMap<>();
        try {
            java.io.File f = linkFile();
            if (!f.isFile()) return;
            for (String line : java.nio.file.Files.readAllLines(f.toPath(), java.nio.charset.StandardCharsets.UTF_8)) {
                int i = line.indexOf('|');
                if (line.startsWith("#") || i < 0) continue;
                java.util.LinkedHashSet<String> set = new java.util.LinkedHashSet<>();
                for (String t : line.substring(i + 1).split(";")) if (!t.isBlank()) set.add(t.trim());
                links.put(line.substring(0, i).trim(), set);
            }
        } catch (Throwable t) { edenmod.api.ModApi.warn(PerimeterMod.ID, "could not read panel links: " + t); }
    }
    private static void saveLinks() {
        try {
            java.io.File f = linkFile();
            f.getParentFile().mkdirs();
            StringBuilder sb = new StringBuilder("# Perimeter control panel links: panel position | linked piece positions\n");
            for (Map.Entry<String, java.util.LinkedHashSet<String>> e : links.entrySet()) {
                if (e.getValue().isEmpty()) continue;
                sb.append(e.getKey()).append(" | ").append(String.join(";", e.getValue())).append('\n');
            }
            java.nio.file.Files.write(f.toPath(), sb.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
        } catch (Throwable t) { edenmod.api.ModApi.warn(PerimeterMod.ID, "could not save panel links: " + t); }
    }

    // ------------------------------------------------------------------ metal detector: beep + red lamp when walked through
    private static final Map<Long, Float> LAST_Z = new HashMap<>();
    private static final Map<Long, Long> ALARM = new HashMap<>();
    static boolean alarm(net.osaris.alchemist.d.c c) {
        Long t = ALARM.get(c.A);
        return t != null && System.nanoTime() - t < 1_500_000_000L;
    }

    static void detectors(List<net.osaris.alchemist.d.c> near, net.osaris.alchemist.c.x p) {
        for (net.osaris.alchemist.d.c c : near) {
            String dr = PerimeterLogic.role(c);
            if (!"detector".equals(dr) && !"bodyscanner".equals(dr)) continue;
            float[] l = PerimeterLogic.local(c, p.ak.x - c.ak.x, p.ak.z - c.ak.z);
            boolean inside = Math.abs(l[0]) < ("bodyscanner".equals(dr) ? 0.5f : 0.55f) && Math.abs(l[1]) < 1.2f && p.ak.y > c.ak.y - 0.5f && p.ak.y < c.ak.y + 2.2f;
            Float prev = LAST_Z.put(c.A, inside ? l[1] : Float.NaN);
            if (inside && prev != null && !prev.isNaN() && (prev < 0f) != (l[1] < 0f) && !alarm(c)) {
                ALARM.put(c.A, System.nanoTime());
                PerimeterLogic.sound(100, c, 0.8f);
                PerimeterLogic.sound(87, c, 0.8f);
            }
        }
    }
}
