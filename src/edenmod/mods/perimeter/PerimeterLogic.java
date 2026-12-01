package edenmod.mods.perimeter;

import com.badlogic.gdx.math.Matrix4;
import com.badlogic.gdx.math.Vector3;
import edenmod.api.ModApi;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Perimeter game logic.
 *
 * Fence tool ("placed like conveyors"): the game's conveyor tool (RoadPoser) is a two-click tool: the first click sets a start
 * point, the second click checks the whole run's cost once (Container.canpay with a multiplier), builds it and the end becomes
 * free again; the run's direction snaps to 15 degree steps (RoadPoser.anglesRond, switched by RoadPoser.snapAngles). Conveyors
 * themselves are spline roads, so RoadPoser.pose() cannot build fence pieces; Perimeter keeps the same flow and reuses the
 * game's own parts of it: the game's placement target (l.R, set by the build ray), RoadPoser's angle snapping and its snap
 * switch, the player's Container.canpay / useEnergy, the world's unlockMilestone and the normal build call
 * (eventManager.demandespawnEvent, which also charges each piece's normal cost), plus the build sound.
 */
final class PerimeterLogic {
    private PerimeterLogic() {}

    static final float SEC = 2.0f;              // section length
    static final int MAX_SECTIONS = 32;         // = sections in the hidden preview descriptor
    static final float ANCHOR = 0.75f;          // snap radius to posts / gate posts / section ends
    static final float WALK_W = 1.25f, DOUBLE_W = 3.1f, SLIDE_W = 2.6f;
    static final float WALK_HINGE = -1.17f, WALK_LEN = 2.30f, DOUBLE_HINGE = 2.96f, DOUBLE_LEN = 2.94f;
    static final float SLIDE_HALF = 2.55f, SLIDE_Z = 0.25f, SLIDE_TRAVEL = 5.15f;

    /** placed pieces of ours (filled by the behaviour update) */
    private static final Map<net.osaris.alchemist.d.c, Boolean> SEEN = new WeakHashMap<>();

    static String role(net.osaris.alchemist.c.be e) {
        if (!(e instanceof net.osaris.alchemist.d.c)) return null;
        net.osaris.alchemist.d.c c = (net.osaris.alchemist.d.c) e;
        return c.dr == null ? null : PerimeterMod.role(c.dr.uid);
    }
    static String fam(net.osaris.alchemist.d.c c) { return c == null || c.dr == null ? "fence" : PerimeterMod.family(c.dr.uid); }
    /** collision height of a fence family (top of the section above its base) */
    static float famTop(String f) {
        switch (f) {
            case "tall": return 3.0f;
            case "wall": return 2.4f;
            case "plinth": return 1.95f;
            case "barbed": return 1.5f;
            case "razor": return 2.8f;
            case "rail": return 1.05f;
            case "jersey": return 0.81f;
            case "water": return 1.0f;
            case "sandbag": return 1.0f;
            case "hesco": return 1.4f;
            case "bump": case "tape": case "rumble": case "line": return 0f;
            case "steel": case "glasswall": return 2.5f;
            case "chain": return 2.1f;
            case "wood": return 1.45f;
            case "jerseyfence": return 2.4f;
            case "bchain": return 0.8f;
            case "platform": return 0f;
            default: return 1.6f;
        }
    }
    static boolean isGate(String r) { return "walk".equals(r) || "double".equals(r) || "sliding".equals(r); }
    /** pieces with an open / closed (on / off) state: the gates and the usable checkpoint pieces */
    static boolean stateful(String r) { return isGate(r) || Checkpoint.usable(r); }
    static boolean isPost(String r) { return "post".equals(r) || "corner".equals(r); }

    static void say(String msg) {
        try {
            net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
            if (p != null && p.bY != null) p.bY.message(msg); else net.osaris.alchemist.i.g.e(msg);
        } catch (Throwable ignored) {}
    }
    static void sound(int id, net.osaris.alchemist.c.be at, float vol) {
        try { net.osaris.alchemist.aj.a(id, at, vol); } catch (Throwable ignored) {}
    }

    // ------------------------------------------------------------------ geometry helpers
    /** piece-local (x, z) -> world offset; local +X = (at.z, -at.x), local +Z = at */
    static float wx(net.osaris.alchemist.d.c c, float lx, float lz) { return lx * c.at.z + lz * c.at.x; }
    static float wz(net.osaris.alchemist.d.c c, float lx, float lz) { return -lx * c.at.x + lz * c.at.z; }
    /** world offset -> piece-local {x, z} */
    static float[] local(net.osaris.alchemist.d.c c, float dx, float dz) { return new float[]{dx * c.at.z - dz * c.at.x, dx * c.at.x + dz * c.at.z}; }
    /** build angle (degrees, the game's l.T) whose local +X points along (dx, dz) */
    static float angleOf(float dx, float dz) { return (float) Math.toDegrees(Math.atan2(-dz, dx)); }

    static boolean placed(net.osaris.alchemist.d.c c) {
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        return c != null && !c.aZ && !"preview".equals(role(c)) && (p == null || p.aA == null || c.aA == null || c.aA == p.aA)
                && (p == null || p.bz == null || p.bz.eu != c);
    }

    /** Our placed pieces near (x, z): collision chunks around the point plus every piece seen this session. */
    static List<net.osaris.alchemist.d.c> near(float x, float z, float radius) {
        List<net.osaris.alchemist.d.c> out = new ArrayList<>();
        Map<Object, Boolean> seen = new IdentityHashMap<>();
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        if (p != null && p.aA != null) {
            Map<Object, Boolean> chunks = new IdentityHashMap<>();
            for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) {
                try {
                    net.osaris.alchemist.world.r r = p.aA.getCollisionChunk(x + i * 4f, z + j * 4f);
                    if (r != null && r != net.osaris.alchemist.world.ae.EMPTY) chunks.put(r, true);
                } catch (Throwable ignored) {}
            }
            for (Object o : chunks.keySet()) {
                java.util.Set<net.osaris.alchemist.c.be> set = ((net.osaris.alchemist.world.r) o).aY;
                if (set == null) continue;
                synchronized (set) {
                    for (net.osaris.alchemist.c.be e : set) {
                        if (role(e) != null && seen.put(e, true) == null) {
                            net.osaris.alchemist.d.c c = (net.osaris.alchemist.d.c) e;
                            if (placed(c) && Math.abs(c.ak.x - x) < radius && Math.abs(c.ak.z - z) < radius) out.add(c);
                        }
                    }
                }
            }
        }
        for (net.osaris.alchemist.d.c c : new ArrayList<>(SEEN.keySet())) {
            if (c != null && seen.put(c, true) == null && placed(c) && role(c) != null
                    && Math.abs(c.ak.x - x) < radius && Math.abs(c.ak.z - z) < radius) out.add(c);
        }
        return out;
    }

    // ------------------------------------------------------------------ behaviour hooks
    static void tick(Object partObj) {
        net.osaris.alchemist.e.a_K part = (net.osaris.alchemist.e.a_K) partObj;
        if (part == null || part.a == null) return;
        net.osaris.alchemist.d.c c = part.a;
        String r = role(c);
        if (r == null) return;
        if (c.dL != null) c.dL.setZero();               // behaviour 35 would lift the piece like an elevator
        if ("preview".equals(r)) return;
        if (stateful(r) && c.A > 0L && c.dB != null) {
            Boolean open = OPEN.get(c.A);
            if (open == null) OPEN.put(c.A, c.dB.m > 0.5f);       // first sight (e.g. after loading): take the saved part state
            else c.dB.m = open ? 1f : 0f;                          // keep every copy's part state = our state (it is what gets saved)
            ALL.put(c, Boolean.TRUE);
        }
        if (placed(c)) SEEN.put(c, Boolean.TRUE);
    }

    /** gate entity id -> open (one state per gate, shared by the client and the local server copy of the piece) */
    private static final Map<Long, Boolean> OPEN = new java.util.concurrent.ConcurrentHashMap<>();
    /** gate entity id -> {animation 0..1, swing side} */
    private static final Map<Long, float[]> ANIM_ID = new java.util.concurrent.ConcurrentHashMap<>();
    /** every copy of our gates (client and local server), to keep their part state in sync */
    private static final Map<net.osaris.alchemist.d.c, Boolean> ALL = new WeakHashMap<>();
    private static final Map<Long, Long> LAST_USE = new java.util.concurrent.ConcurrentHashMap<>();
    private static int useLogs;

    /**
     * 0.1.1 fix: one use of a gate reaches this hook more than once - the game hands the interaction to its local server
     * (part.b(server player)) and to the client (part.b(client player)), and each call toggles the part's state m. In 0.1.0 the
     * gate read m and ignored calls whose user was not the local player, so the two toggles cancelled out and the gate never
     * opened. Now the gate has its own state per entity id, toggled once per use (calls for the same gate within 0.35 s are the
     * same use), whoever the user object is.
     */
    static boolean onUse(Object partObj, Object userObj) {
        net.osaris.alchemist.e.a_K part = (net.osaris.alchemist.e.a_K) partObj;
        if (part == null || part.a == null) return false;
        net.osaris.alchemist.d.c c = part.a;
        String r = role(c);
        if (r == null) return false;                                  // not ours: other mods / vanilla
        if (!stateful(r) && !Checkpoint.isPanel(r)) return true;      // fences / static pieces: nothing to use (and no elevator panel)
        long id = c.A;
        long now = System.nanoTime();
        Long last = LAST_USE.get(id);
        boolean dup = last != null && now - last < 350_000_000L;
        if (useLogs < 40) {
            useLogs++;
            ModApi.log(PerimeterMod.ID, String.format(Locale.ROOT, "use %s id %d part %d m=%.0f user=%s local=%b%s", r, id, part.c, c.dB == null ? -1f : c.dB.m,
                    userObj == null ? "null" : userObj.getClass().getSimpleName(), userObj == net.osaris.alchemist.u.Z, dup ? " (same use)" : ""));
        }
        if (dup) return true;
        LAST_USE.put(id, now);
        if (!ModApi.isOn(PerimeterMod.ID)) {
            say("Perimeter is switched off in the mod menu (F8 or /mods)");
            return true;
        }
        if (Checkpoint.isPanel(r)) { Checkpoint.panelUse(c); return true; }
        if (Checkpoint.pairingUse(c)) return true;                     // control panel pairing mode: link / unlink instead
        Boolean cur = OPEN.get(id);
        setOpen(c, r, !(cur != null ? cur : false), net.osaris.alchemist.u.Z);
        return true;
    }

    static boolean isOpen(net.osaris.alchemist.d.c c) {
        Boolean o = OPEN.get(c.A);
        return o != null ? o : (c.dB != null && c.dB.m > 0.5f);
    }

    /** sets a gate / checkpoint piece open or closed (used by a player, a control panel or a traffic light link) */
    static void setOpen(net.osaris.alchemist.d.c c, String r, boolean open, net.osaris.alchemist.c.x p) {
        long id = c.A;
        Boolean was = OPEN.get(id);
        if (was != null && was == open) return;
        OPEN.put(id, open);
        if (open) OPENED.put(id, System.nanoTime());
        float[] st = ANIM_ID.get(id);
        if (st == null) { st = new float[]{open ? 0f : 1f, 1f}; ANIM_ID.put(id, st); }
        boolean away = (isGate(r) && !"sliding".equals(r)) || Checkpoint.away(r);
        if (open && st[0] < 0.02f && away && p != null) {             // swing away from the player
            float[] l = local(c, p.ak.x - c.ak.x, p.ak.z - c.ak.z);
            st[1] = l[1] > 0f ? -1f : 1f;
        }
        syncParts(id, open);
        Checkpoint.Spec sp = Checkpoint.spec(r);
        int snd = sp == null ? (open ? 7 : 6) : (open ? sp.soundOpen : sp.soundClose);
        if (snd >= 0) sound(snd, c, 0.6f);
    }
    private static final Map<Long, Long> OPENED = new java.util.concurrent.ConcurrentHashMap<>();

    private static void syncParts(long id, boolean open) {
        for (net.osaris.alchemist.d.c o : new ArrayList<>(ALL.keySet())) if (o != null && o.A == id && o.dB != null) o.dB.m = open ? 1f : 0f;
    }

    private static float ease(float t) { t = Math.max(0f, Math.min(1f, t)); return t * t * (3f - 2f * t); }
    private static float duration(String r) { return Checkpoint.isProp(r) ? Checkpoint.dur(r) : "walk".equals(r) ? 1.2f : "double".equals(r) ? 3.0f : 3.5f; }

    /** Gates: animation towards the open state; time based, eased; once per gate id per frame. */
    private static void animate(float dt) {
        java.util.Set<Long> done = new java.util.HashSet<>();
        for (net.osaris.alchemist.d.c c : new ArrayList<>(SEEN.keySet())) {
            if (c == null || c.aZ) continue;
            String r = role(c);
            if (!stateful(r) || !done.add(c.A)) continue;
            Checkpoint.Spec sp = Checkpoint.spec(r);
            if (sp != null && sp.auto > 0f && Boolean.TRUE.equals(OPEN.get(c.A))) {      // closes again by itself
                Long t0 = OPENED.get(c.A);
                if (t0 == null) OPENED.put(c.A, System.nanoTime());
                else if (System.nanoTime() - t0 > (long) (sp.auto * 1e9)) {
                    setOpen(c, r, false, null);
                    float[] s0 = ANIM_ID.get(c.A);
                    if (sp.snapBack && s0 != null) s0[0] = 0f;                // turnstile: looks the same after a third of a turn
                }
            }
            Boolean o = OPEN.get(c.A);
            float target = (o != null ? o : (c.dB != null && c.dB.m > 0.5f)) ? 1f : 0f;
            float[] st = ANIM_ID.get(c.A);
            if (st == null) { ANIM_ID.put(c.A, new float[]{target, 1f}); continue; }   // loaded open stays open, no animation
            if (st[0] == target) continue;
            float step = dt / duration(r);
            st[0] = target > st[0] ? Math.min(target, st[0] + step) : Math.max(target, st[0] - step);
        }
    }

    static float swing(net.osaris.alchemist.d.c c) {
        float[] st = ANIM_ID.get(c.A);
        if (st != null) return ease(st[0]);
        Boolean o = OPEN.get(c.A);
        return (o != null ? o : (c.dB != null && c.dB.m > 0.5f)) ? 1f : 0f;
    }
    static float side(net.osaris.alchemist.d.c c) { float[] st = ANIM_ID.get(c.A); return st == null ? 1f : st[1]; }

    /** degrees the leaf frame turns (libGDX rotate(Y, a)); left/walk leaves turn by -side*a, the mirrored right leaf by +side*a */
    static float leafAngle(String r, net.osaris.alchemist.d.c c, boolean right) {
        float a = swing(c) * ("walk".equals(r) ? 90f : 85f);
        float s = side(c);
        return right ? s * a : -s * a;
    }

    static void matrix(Object partObj, Object matrixObj) {
        net.osaris.alchemist.e.a_K part = (net.osaris.alchemist.e.a_K) partObj;
        if (part == null || part.a == null || part.h == null) return;
        net.osaris.alchemist.d.c c = part.a;
        String r = role(c);
        if (r == null) return;
        Matrix4 m = (Matrix4) matrixObj;
        if ("preview".equals(r)) { previewMatrix(c, part, m); return; }
        if (Checkpoint.isProp(r)) { Checkpoint.matrix(c, r, part, m); return; }
        if (part == c.dB || !isGate(r)) return;
        if ("sliding".equals(r)) {
            float e = swing(c);
            if (e > 0f) m.translate(-SLIDE_TRAVEL * e, 0f, 0f);
            return;
        }
        boolean right = part.h.angleY > 90f;
        float a = leafAngle(r, c, right);
        if (a != 0f) m.rotate(Vector3.Y, a);
    }

    // ------------------------------------------------------------------ per frame
    private static boolean wasOn = true;

    static void frame() {
        float dt = com.badlogic.gdx.Gdx.graphics == null ? 0.016f : Math.min(0.1f, com.badlogic.gdx.Gdx.graphics.getDeltaTime());
        try { animate(dt); } catch (Throwable t) { ModApi.error(PerimeterMod.ID, "gate animation", t); }
        try { guard(); } catch (Throwable t) { ModApi.error(PerimeterMod.ID, "fence collision", t); }
        try { tool(); } catch (Throwable t) { ModApi.error(PerimeterMod.ID, "fence tool", t); resetTool(); restoreGhost(); }
        try { Checkpoint.frame(); } catch (Throwable t) { ModApi.error(PerimeterMod.ID, "checkpoint", t); }
        try { runRemoval(); } catch (Throwable t) { ModApi.error(PerimeterMod.ID, "fence run removal", t); cand = null; REMOVE.clear(); }
    }

    // ------------------------------------------------------------------ Shift + deconstruct = remove the whole fence run
    // The game deconstructs by holding the deconstruct button on a piece (l.u = in progress, l.ae = target, l.ah = aiming at a
    // piece); when the progress bar is full it sends Transaction.requestPickupEntity(piece, player), which removes the piece and
    // refunds its cost. Holding Shift while deconstructing is the game's own "whole line" modifier for conveyors (it checks key 59
    // in the same code). Perimeter watches that: when a fence section / post deconstructed with Shift held is gone, every piece
    // of the connected run is sent through the same requestPickupEntity (normal refund), a few per frame. Runs are worked out from
    // the pieces' positions (so they work after save / load) and stop at gates.
    static final int MAX_RUN = 512;
    private static net.osaris.alchemist.d.c cand;
    private static float[] candGeo;
    private static String candFam = "fence";
    private static boolean candShift;
    private static long candTime;
    private static final java.util.ArrayDeque<net.osaris.alchemist.d.c> REMOVE = new java.util.ArrayDeque<>();

    private static boolean shiftDown() {
        try {
            com.badlogic.gdx.utils.IntIntMap f = net.osaris.alchemist.l.f;
            if (f != null && (f.containsKey(59) || f.containsKey(60))) return true;
        } catch (Throwable ignored) {}
        try {
            return com.badlogic.gdx.Gdx.input != null && (com.badlogic.gdx.Gdx.input.isKeyPressed(59) || com.badlogic.gdx.Gdx.input.isKeyPressed(60));
        } catch (Throwable t) { return false; }
    }

    static boolean shiftDownPublic() { return shiftDown(); }
    static boolean isFence(String r) { return "section".equals(r) || isPost(r); }

    /** {x, y, z, ux, uz, half}: centre, world direction of local +X, half length (0 for posts) */
    static float[] geo(net.osaris.alchemist.d.c c) {
        String r = role(c);
        return new float[]{c.ak.x, c.ak.y, c.ak.z, c.at.z, -c.at.x, "section".equals(r) ? SEC / 2 : 0f};
    }

    private static float endToSeg(float[] a, float[] b) {
        float[] s = {b[0] - b[3] * b[5], b[2] - b[4] * b[5], b[0] + b[3] * b[5], b[2] + b[4] * b[5]};
        float d1 = dist(s, a[0] - a[3] * a[5], a[2] - a[4] * a[5]);
        float d2 = dist(s, a[0] + a[3] * a[5], a[2] + a[4] * a[5]);
        return Math.min(d1, d2);
    }
    static boolean connected(float[] a, float[] b) {
        return Math.abs(a[1] - b[1]) < 1.2f && (endToSeg(a, b) < 0.3f || endToSeg(b, a) < 0.3f);
    }

    private static void runRemoval() {
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        if (p == null || p.aZ) { cand = null; REMOVE.clear(); return; }
        // send queued removals (normal deconstruct transaction, normal refund)
        for (int i = 0; i < 24 && !REMOVE.isEmpty(); i++) {
            net.osaris.alchemist.d.c c = REMOVE.poll();
            if (c != null && !c.aZ && c.A > 0L) net.osaris.alchemist.multiplayer.Transaction.requestPickupEntity(c, p);
        }
        if (!ModApi.isOn(PerimeterMod.ID)) { cand = null; return; }
        net.osaris.alchemist.d.c t = net.osaris.alchemist.l.ae;
        boolean decon = net.osaris.alchemist.l.u && net.osaris.alchemist.l.ah && t != null && !t.aZ && isFence(role(t));
        long now = System.nanoTime();
        if (decon) {
            if (t != cand) { cand = t; candGeo = geo(t); candFam = fam(t); }
            candShift = shiftDown();
            candTime = now;
            return;
        }
        if (cand == null) return;
        if (cand.aZ) {
            net.osaris.alchemist.d.c gone = cand;
            float[] g = candGeo;
            boolean sh = candShift;
            cand = null;
            if (sh) queueRun(gone, g);
        } else if (now - candTime > 3_000_000_000L) cand = null;
    }

    private static void queueRun(net.osaris.alchemist.d.c gone, float[] g0) {
        Map<Object, Boolean> seen = new IdentityHashMap<>();
        java.util.Set<Long> ids = new java.util.HashSet<>();
        String runFam = candFam;                    // 0.2.0: a run is one fence type; it stops at other types and at gates
        seen.put(gone, true);
        ids.add(gone.A);
        java.util.ArrayDeque<float[]> q = new java.util.ArrayDeque<>();
        q.add(g0);
        List<net.osaris.alchemist.d.c> run = new ArrayList<>();
        while (!q.isEmpty() && run.size() < MAX_RUN) {
            float[] g = q.poll();
            for (net.osaris.alchemist.d.c c : near(g[0], g[2], SEC + 1.5f)) {
                if (c.aZ || seen.containsKey(c) || ids.contains(c.A) || !isFence(role(c)) || !runFam.equals(fam(c))) continue;
                float[] h = geo(c);
                if (!connected(g, h)) continue;
                seen.put(c, true); ids.add(c.A);
                run.add(c); q.add(h);
                if (run.size() >= MAX_RUN) break;
            }
        }
        if (run.isEmpty()) return;
        REMOVE.addAll(run);
        ModApi.log(PerimeterMod.ID, "Shift-deconstruct: removing the fence run, " + run.size() + " more piece(s)");
        say("Removing the whole fence run (" + (run.size() + 1) + " pieces)" + (run.size() >= MAX_RUN ? " - limit " + MAX_RUN + " reached" : ""));
    }

    // ------------------------------------------------------------------ fence tool
    private static boolean started;                 // a start point is set
    private static final Vector3 start = new Vector3();
    private static int startNeed;                   // post to build at the start with the next segment: 0 none, 1 end post, 2 corner post, 3 = chain joint (decided by the turn)
    private static float baseAngle = Float.NaN;     // radians, direction to snap relative to (previous segment / anchored piece)
    private static boolean segmentsBuilt;
    // last placement target (from placement())
    private static final Vector3 cursor = new Vector3();
    private static int cursorAnchor;                // 0 none, 1 existing post / gate post, 2 bare section end (needs a corner post)
    private static float cursorAnchorAngle = Float.NaN;
    private static boolean haveCursor;
    // current plan
    private static int planN;
    private static final float[] px = new float[MAX_SECTIONS], py = new float[MAX_SECTIONS], pz = new float[MAX_SECTIONS];
    private static float planT, planAngle;
    private static final Vector3 planEnd = new Vector3();
    private static boolean planStartPost, planStartCorner, planEndPost;
    // preview ghost
    private static net.osaris.alchemist.d.c preview;   // the current family's preview
    private static final Map<String, net.osaris.alchemist.d.c> PREVIEWS = new java.util.HashMap<>();
    private static net.osaris.alchemist.b.f swappedItem;
    private static net.osaris.alchemist.c.be savedGhost;
    private static Method anglesRond;
    private static boolean anglesRondFailed;

    private static String toolFam = "fence";
    static boolean hasPost(String fam) { return PerimeterMod.uid("post", fam) != 0; }
    /** runs whose section model already has its post / bollard / stake at the -X (start) end: only the open END of a run
     *  needs an extra post (0.6.1, so the chain / tape / wall does not end in the air) */
    static boolean postInSection(String fam) { return "bchain".equals(fam) || "tape".equals(fam) || "steel".equals(fam) || "glasswall".equals(fam); }
    private static boolean holdingSection(net.osaris.alchemist.c.x p) {
        return p != null && p.bz != null && p.bz.ep != null && "section".equals(PerimeterMod.role(p.bz.ep.uid));
    }

    private static void tool() {
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        boolean on = ModApi.isOn(PerimeterMod.ID);
        boolean active = on && p != null && !p.aZ && holdingSection(p) && p.f_() == null;
        if (!active) {
            if (started) finishChain(p, on && p != null && !p.aZ);
            restoreGhost();
            wasOn = on;
            return;
        }
        String hf = PerimeterMod.family(p.bz.ep.uid);
        if (!hf.equals(toolFam)) {                  // switched to another fence type: end the current run first
            if (started) finishChain(p, true);
            restoreGhost();
            toolFam = hf;
        }
        int build = net.osaris.alchemist.l.g() ? 3 : 2, other = build == 3 ? 2 : 3;
        if (p.e == build && !p.cf) { p.e = 0; click(p); }
        else if (p.e == other && started && !p.cf) { p.e = 0; finishChain(p, true); }
        if (started) showPreview(p); else restoreGhost();
    }

    static void resetTool() {
        started = false; startNeed = 0; baseAngle = Float.NaN; segmentsBuilt = false; planN = 0;
    }

    /** End of l.e(): the game's build target for the held piece. Snaps the fence tool / gates. */
    static void placement() {
        try { gateAim(); } catch (Throwable t) { if (aimErrors++ < 3) ModApi.error(PerimeterMod.ID, "gate aim", t); }
        try { fenceNoUse(); } catch (Throwable ignored) {}
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        if (p == null || p.bz == null || p.bz.ep == null || !ModApi.isOn(PerimeterMod.ID)) return;
        String r = PerimeterMod.role(p.bz.ep.uid);
        Vector3 R = net.osaris.alchemist.l.R;
        if (r == null || R == null) return;
        if (isGate(r)) { gateSnap(R); return; }
        if (!"section".equals(r)) return;
        cursor.set(R);
        cursorAnchor = 0; cursorAnchorAngle = Float.NaN;
        anchor(cursor);
        haveCursor = true;
        if (cursorAnchor != 0) R.set(cursor);           // the normal single-piece ghost shows the snap before the first click
        if (started) plan();
    }

    // ------------------------------------------------------------------ gate aim (0.1.2)
    // The game picks the piece under the crosshair with the parts' real triangles (d.c.a(ray): collider spheres first, then
    // Part.intersect on each part's mesh), so the gaps between a gate's bars were misses. At the end of the game's target
    // search (l.e(), our placement hook runs just before its last call) we test the ray against a solid box around every gate
    // leaf at its current (animated) position; if that box is hit and nothing nearer was hit, the gate becomes the game's
    // target (l.ae / l.af / l.ah), exactly as if a bar had been hit. Only the aim target changes: collision is untouched.
    private static int aimErrors;
    static final float AIM_REACH = 6.0f;

    private static void gateAim() {
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        com.badlogic.gdx.graphics.PerspectiveCamera cam = net.osaris.alchemist.l.e;
        if (p == null || p.aZ || cam == null || p.f_() != null || !ModApi.isOn(PerimeterMod.ID)) return;
        if (p.bz != null && p.bz.ep != null && PerimeterMod.role(p.bz.ep.uid) != null) return;   // building our pieces: leave the target alone
        net.osaris.alchemist.d.c cur = net.osaris.alchemist.l.ae;
        if (cur != null && stateful(role(cur))) return;
        Vector3 F = net.osaris.alchemist.u.F;
        float ox = cam.position.x - (F == null ? 0f : F.x), oy = cam.position.y - (F == null ? 0f : F.y), oz = cam.position.z - (F == null ? 0f : F.z);
        Vector3 d = cam.direction;
        float limit = AIM_REACH;
        if (net.osaris.alchemist.l.be && net.osaris.alchemist.l.bd != null) limit = Math.min(limit, dist3(net.osaris.alchemist.l.bd, ox, oy, oz));
        Vector3 P = net.osaris.alchemist.l.P;
        if (P != null) { float tp = dist3(P, ox, oy, oz); if (tp > 0.05f) limit = Math.min(limit, tp + 0.05f); }
        net.osaris.alchemist.d.c best = null;
        float bt = limit;
        for (net.osaris.alchemist.d.c c : near(ox, oz, AIM_REACH + 8f)) {
            String r = role(c);
            if (c.aZ) continue;
            float t;
            if (isGate(r)) t = gateHit(c, r, ox, oy, oz, d.x, d.y, d.z);
            else {
                float[] b = Checkpoint.aimBox(c, r);
                if (b == null) continue;
                t = boxHit(c, b, ox, oy, oz, d.x, d.y, d.z);
            }
            if (t >= 0f && t < bt) { bt = t; best = c; }
        }
        if (best == null) return;
        net.osaris.alchemist.l.ae = best;
        String br = role(best);
        net.osaris.alchemist.l.af = stateful(br) || Checkpoint.isPanel(br) ? best.dB : null;   // static pieces: no use prompt
        net.osaris.alchemist.l.ah = true;
        net.osaris.alchemist.l.be = true;
        if (net.osaris.alchemist.l.bd != null) net.osaris.alchemist.l.bd.set(ox + d.x * bt, oy + d.y * bt, oz + d.z * bt);
    }

    /**
     * 0.1.2: fences are not usable. The game shows "Use <piece>" for the aimed part (l.af) whenever its behaviour says it is
     * interactive, which behaviour 35 always does. For our fence pieces the aimed part is cleared, so the game shows only the
     * piece name (like any non-usable piece) and the use key does nothing visible. The aimed piece itself (l.ae / l.ah) stays,
     * so deconstructing fences (and Shift run removal) works as before.
     */
    private static void fenceNoUse() {
        net.osaris.alchemist.d.c t = net.osaris.alchemist.l.ae;
        String r = role(t);
        if (t != null && (isFence(r) || Checkpoint.isStatic(r))) net.osaris.alchemist.l.af = null;
    }

    /** ray (world) -> hit distance on a piece-local box {x0, x1, y0, y1, z0, z1}, or -1 */
    private static float boxHit(net.osaris.alchemist.d.c c, float[] b, float ox, float oy, float oz, float dx, float dy, float dz) {
        float[] o = local(c, ox - c.ak.x, oz - c.ak.z);
        float[] v = local(c, dx, dz);
        float[][] slabs = {{o[0], v[0], b[0], b[1]}, {oy - c.ak.y, dy, b[2], b[3]}, {o[1], v[1], b[4], b[5]}};
        float t0 = 0f, t1 = Float.MAX_VALUE;
        for (float[] sl : slabs) {
            if (Math.abs(sl[1]) < 1e-7f) { if (sl[0] < sl[2] || sl[0] > sl[3]) return -1f; continue; }
            float a = (sl[2] - sl[0]) / sl[1], bb = (sl[3] - sl[0]) / sl[1];
            if (a > bb) { float tmp = a; a = bb; bb = tmp; }
            t0 = Math.max(t0, a); t1 = Math.min(t1, bb);
            if (t0 > t1) return -1f;
        }
        return t0;
    }

    private static float dist3(Vector3 v, float x, float y, float z) {
        float dx = v.x - x, dy = v.y - y, dz = v.z - z;
        return (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
    }

    /** ray (world) -> nearest hit distance on any leaf box of the gate, or -1 */
    private static float gateHit(net.osaris.alchemist.d.c c, String r, float ox, float oy, float oz, float dx, float dy, float dz) {
        float[] o = local(c, ox - c.ak.x, oz - c.ak.z);
        float[] v = local(c, dx, dz);
        float py = oy - c.ak.y;
        float best = -1f;
        if ("walk".equals(r)) {
            double a = Math.toRadians(leafAngle(r, c, false));
            best = leafHit(o, py, v, dy, WALK_HINGE, 0f, (float) Math.cos(a), (float) -Math.sin(a), WALK_LEN, 1.65f, best);
        } else if ("double".equals(r)) {
            double al = Math.toRadians(leafAngle(r, c, false)), ar = Math.toRadians(leafAngle(r, c, true));
            best = leafHit(o, py, v, dy, -DOUBLE_HINGE, 0f, (float) Math.cos(al), (float) -Math.sin(al), DOUBLE_LEN, 1.95f, best);
            best = leafHit(o, py, v, dy, DOUBLE_HINGE, 0f, (float) -Math.cos(ar), (float) Math.sin(ar), DOUBLE_LEN, 1.95f, best);
        } else if ("sliding".equals(r)) {
            float off = -SLIDE_TRAVEL * swing(c);
            best = leafHit(o, py, v, dy, -SLIDE_HALF + off, SLIDE_Z, 1f, 0f, 2 * SLIDE_HALF, 1.95f, best);
        }
        return best;
    }

    /** slab test against the box x' in [0, len], y in [0, top], z' in [-0.15, 0.15] of a leaf with hinge h and direction u */
    private static float leafHit(float[] o, float oy, float[] v, float vy, float hx, float hz, float ux, float uz, float len, float top, float best) {
        float rx = o[0] - hx, rz = o[1] - hz;
        float px = rx * ux + rz * uz, pz = -rx * uz + rz * ux;
        float qx = v[0] * ux + v[1] * uz, qz = -v[0] * uz + v[1] * ux;
        float t0 = 0f, t1 = Float.MAX_VALUE;
        float[][] slabs = {{px, qx, 0f, len}, {oy, vy, 0f, top}, {pz, qz, -0.15f, 0.15f}};
        for (float[] s : slabs) {
            if (Math.abs(s[1]) < 1e-7f) { if (s[0] < s[2] || s[0] > s[3]) return best; continue; }
            float a = (s[2] - s[0]) / s[1], b = (s[3] - s[0]) / s[1];
            if (a > b) { float tmp = a; a = b; b = tmp; }
            t0 = Math.max(t0, a); t1 = Math.min(t1, b);
            if (t0 > t1) return best;
        }
        return best < 0f || t0 < best ? t0 : best;
    }

    /** Snap to existing posts, gate posts and section ends within ANCHOR (posts win). */
    private static void anchor(Vector3 v) {
        float best = ANCHOR, bx = 0, by = 0, bz = 0, ba = Float.NaN;
        int kind = 0;
        for (net.osaris.alchemist.d.c c : near(v.x, v.z, 8f)) {
            if (Math.abs(c.ak.y - v.y) > 1.5f) continue;
            String r = role(c);
            float ang = (float) Math.atan2(-c.at.x, c.at.z);    // world direction of the piece's local +X
            float[][] pts;
            int k;
            if (isPost(r)) { pts = new float[][]{{0, 0}}; k = 1; }
            else if ("walk".equals(r)) { pts = new float[][]{{-WALK_W, 0}, {WALK_W, 0}}; k = 1; }
            else if ("double".equals(r)) { pts = new float[][]{{-DOUBLE_W, 0}, {DOUBLE_W, 0}}; k = 1; }
            else if ("sliding".equals(r)) { pts = new float[][]{{-SLIDE_W, 0}, {SLIDE_W, 0}}; k = 1; }
            else if ("section".equals(r)) { pts = new float[][]{{-SEC / 2, 0}, {SEC / 2, 0}}; k = 2; }
            else continue;
            for (float[] q : pts) {
                float x = c.ak.x + wx(c, q[0], q[1]), z = c.ak.z + wz(c, q[0], q[1]);
                float d = (float) Math.hypot(x - v.x, z - v.z) + (k == 2 ? 0.05f : 0f);   // prefer posts at the same spot
                if (d < best) { best = d; bx = x; by = c.ak.y; bz = z; kind = k; ba = ang; }
            }
        }
        if (kind != 0) { v.set(bx, by, bz); cursorAnchor = kind; cursorAnchorAngle = ba; }
    }

    private static float snapAngle(float a) {
        if (!net.osaris.alchemist.world.road.RoadPoser.snapAngles) return a;
        float base = Float.isNaN(baseAngle) ? 0f : baseAngle;
        float rel = a - base;
        float snapped = Float.NaN;
        if (!anglesRondFailed) {
            try {
                if (anglesRond == null) {
                    anglesRond = net.osaris.alchemist.world.road.RoadPoser.class.getDeclaredMethod("anglesRond", float.class);
                    anglesRond.setAccessible(true);
                }
                snapped = (Float) anglesRond.invoke(null, rel);
            } catch (Throwable t) {
                anglesRondFailed = true;
                ModApi.warn(PerimeterMod.ID, "conveyor angle snap not available (" + t + "), using 15 degree steps");
            }
        }
        if (Float.isNaN(snapped)) { double st = Math.toRadians(15); snapped = (float) (Math.round(rel / st) * st); }
        return base + snapped;
    }

    private static float groundY(float x, float z, float lin) {
        try {
            net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
            net.osaris.alchemist.world.ae w = p != null && p.aA != null ? p.aA : net.osaris.alchemist.u.fT;
            if (w == null) return lin;
            float h = w.getHauteurAt(x, lin + 2f, z);
            return Math.abs(h - lin) < 0.75f ? h : lin;
        } catch (Throwable t) { return lin; }
    }

    /** Lays the run out from the start to the current cursor. */
    private static void plan() {
        planN = 0;
        if (!started || !haveCursor) return;
        float dx = cursor.x - start.x, dz = cursor.z - start.z;
        float L = (float) Math.hypot(dx, dz);
        if (L < 0.3f) return;
        boolean anchored = cursorAnchor != 0;
        float a = (float) Math.atan2(dz, dx);
        if (!anchored) a = snapAngle(a);
        float ux = (float) Math.cos(a), uz = (float) Math.sin(a);
        if (!anchored) L = Math.max(SEC, Math.round(L / SEC) * SEC);
        L = Math.min(L, SEC * MAX_SECTIONS);
        float ey = anchored ? cursor.y : groundY(start.x + ux * L, start.z + uz * L, cursor.y);
        planEnd.set(start.x + ux * L, ey, start.z + uz * L);
        int n = Math.max(1, (int) Math.ceil(L / SEC - 1e-3f));
        n = Math.min(n, MAX_SECTIONS);
        for (int i = 0; i < n; i++) {
            float d = L < SEC ? L / 2f : (i == n - 1 ? L - SEC / 2f : SEC * i + SEC / 2f);
            float t = d / L;
            float x = start.x + ux * d, z = start.z + uz * d;
            px[i] = x; pz[i] = z; py[i] = groundY(x, z, start.y + (ey - start.y) * t);
        }
        planN = n;
        planAngle = a;
        planT = angleOf(ux, uz);
        boolean turn = !Float.isNaN(baseAngle) && Math.abs(wrap(a - baseAngle)) > Math.toRadians(5);
        planStartCorner = startNeed == 2 || (startNeed == 3 && turn);
        planStartPost = startNeed == 1 || planStartCorner;
        planEndPost = cursorAnchor != 1;
        if (!hasPost(toolFam)) { planStartPost = false; planStartCorner = false; planEndPost = false; }   // barriers / bumps: no posts
        if (postInSection(toolFam)) { planStartPost = false; planStartCorner = false; }   // the first section brings its own post / stake
    }

    private static float wrap(float a) {
        while (a > Math.PI) a -= 2 * Math.PI;
        while (a < -Math.PI) a += 2 * Math.PI;
        return a;
    }

    private static void click(net.osaris.alchemist.c.x p) {
        if (!haveCursor) return;
        if (!started) {
            if (!net.osaris.alchemist.l.Z && cursorAnchor == 0) { say("Aim at the ground to start a fence"); return; }
            start.set(cursor);
            started = true; segmentsBuilt = false;
            startNeed = cursorAnchor == 1 ? 0 : cursorAnchor == 2 ? 2 : 1;
            baseAngle = cursorAnchorAngle;
            planN = 0;
            sound(23, p, 0.4f);
            return;
        }
        plan();
        if (planN == 0) return;
        int secUid = PerimeterMod.uid("section", toolFam), postUid = PerimeterMod.uid("post", toolFam), cornerUid = PerimeterMod.uid("corner", toolFam);
        boolean endAnchoredCorner = cursorAnchor == 2 && postUid != 0 && !postInSection(toolFam);
        // the whole run is paid in one check, like a conveyor run
        Map<net.osaris.alchemist.b.f, Integer> need = new LinkedHashMap<>();
        net.osaris.alchemist.b.f secItem = item(secUid);
        addCost(need, secItem, planN);
        if (planStartPost) addCost(need, item(planStartCorner ? cornerUid : postUid), 1);
        if (endAnchoredCorner) addCost(need, item(cornerUid), 1);
        if (!canPay(p, need)) return;
        float energy = secItem != null && secItem.ec != null ? secItem.ec.productionTime * 10f : 0f;
        if (!p.bY.canuseEnergy(energy)) { say("Not enough energy"); return; }
        net.osaris.alchemist.d.f em = p.aA.eventManager;
        try { p.aA.unlockMilestone(secItem != null ? secItem : p.bz); } catch (Throwable ignored) {}
        p.bY.useEnergy(energy);
        for (int i = 0; i < planN; i++) em.demandespawnEvent(secUid, new Vector3(px[i], py[i], pz[i]), planT, 0, p, true, 0L, 0L, null);
        if (planStartPost) em.demandespawnEvent(planStartCorner ? cornerUid : postUid, new Vector3(start), planT, 0, p, true, 0L, 0L, null);
        if (endAnchoredCorner) em.demandespawnEvent(cornerUid, new Vector3(planEnd), planT, 0, p, true, 0L, 0L, null);
        sound(23, p, 1f);
        net.osaris.alchemist.l.aB = true;
        net.osaris.alchemist.l.aC = 1.0f;
        segmentsBuilt = true;
        if (cursorAnchor != 0) {                    // joined an existing post / gate / fence: the run is closed
            resetTool();
            return;
        }
        start.set(planEnd);                         // conveyor style: keep going from the end
        startNeed = 3;
        baseAngle = planAngle;
        planN = 0;
    }

    /** Ends the chain: an open end gets its End Post. */
    private static void finishChain(net.osaris.alchemist.c.x p, boolean build) {
        boolean pending = started && segmentsBuilt && startNeed == 3;
        Vector3 at = new Vector3(start);
        float T = planT;
        resetTool();
        restoreGhost();
        if (!pending || !build || p == null) return;
        int postUid = PerimeterMod.uid("post", toolFam);
        if (postUid == 0) return;
        Map<net.osaris.alchemist.b.f, Integer> need = new LinkedHashMap<>();
        addCost(need, item(postUid), 1);
        if (!canPay(p, need)) return;
        p.aA.eventManager.demandespawnEvent(postUid, at, T, 0, p, true, 0L, 0L, null);
        sound(23, p, 0.6f);
    }

    static net.osaris.alchemist.b.f item(int uid) {
        try {
            net.osaris.alchemist.b.f f = net.osaris.alchemist.b.f.d(uid);
            return f != null && f.ep != null && f.ep.uid == uid ? f : null;
        } catch (Throwable t) { return null; }
    }

    private static void addCost(Map<net.osaris.alchemist.b.f, Integer> need, net.osaris.alchemist.b.f it, int times) {
        if (it == null || it.ep == null) return;
        net.osaris.alchemist.descriptors.Cost cost = it.ep.cost != null ? it.ep.cost : it.ec;
        if (cost == null || cost.element == null || cost.amount == null) return;
        for (int i = 0; i < cost.element.length && i < cost.amount.length; i++) {
            if (cost.element[i] == null) continue;
            need.merge(cost.element[i], cost.amount[i] * times, Integer::sum);
        }
    }

    private static boolean canPay(net.osaris.alchemist.c.x p, Map<net.osaris.alchemist.b.f, Integer> need) {
        if (p.bZ) return true;                      // creative
        for (Map.Entry<net.osaris.alchemist.b.f, Integer> e : need.entrySet()) {
            int have = p.bY.hasElement(e.getKey());
            if (have < e.getValue()) {
                String name = e.getKey().ev;
                try { name = net.osaris.alchemist.as.a(name); } catch (Throwable ignored) {}
                say(String.format(Locale.ROOT, "Not enough %s for this fence (%d/%d)", name, have, e.getValue()));
                return false;
            }
        }
        return true;
    }

    // ------------------------------------------------------------------ preview ghost (hidden "fence-preview" piece)
    private static void showPreview(net.osaris.alchemist.c.x p) {
        preview = PREVIEWS.get(toolFam);
        if (preview == null || preview.aZ) {
            int uid = PerimeterMod.uid("preview", toolFam);
            if (uid == 0 || net.osaris.alchemist.world.al.a == null) return;
            int k = Math.max(0, PerimeterMod.FAMILIES.indexOf(toolFam));
            preview = net.osaris.alchemist.world.al.a.eventManager.spawnEvent(uid, new Vector3(), new Vector3(), 0, 0x7E0D0001L + k, 0L, 0, 0f, false, 0L, 0L, null);
            if (preview == null) return;
            PREVIEWS.put(toolFam, preview);
        }
        net.osaris.alchemist.b.f it = p.bz;
        if (swappedItem != it) {
            restoreGhost();
            swappedItem = it;
            savedGhost = it.eu;
        }
        it.eu = preview;
    }

    static void restoreGhost() {
        if (swappedItem != null) {
            if (swappedItem.eu == preview) swappedItem.eu = savedGhost;
            swappedItem = null;
            savedGhost = null;
        }
    }

    private static void previewMatrix(net.osaris.alchemist.d.c c, net.osaris.alchemist.e.a_K part, Matrix4 m) {
        int idx = -1;
        if (part == c.dB) idx = 0;
        else if (c.dA != null) {
            int k = 1;
            for (net.osaris.alchemist.e.a_K q : c.dA) {
                if (q == c.dB) continue;
                if (q == part) { idx = k; break; }
                k++;
            }
        }
        boolean show = false;
        float x = 0, y = 0, z = 0;
        if (c != preview || swappedItem == null) idx = -1;          // other families' previews stay hidden
        if (started && idx >= 0 && idx < MAX_SECTIONS) {
            if (idx < planN) { show = true; x = px[idx]; y = py[idx]; z = pz[idx]; }
        } else if (started && !hasPost(toolFam)) {
            show = false;
        } else if (started && idx == MAX_SECTIONS) {            // start post
            show = planN > 0 ? planStartPost : startNeed != 0 && startNeed != 3;
            x = start.x; y = start.y; z = start.z;
            if (planN == 0 && startNeed == 3) show = true;     // joint of a chain: show where the run continues from
        } else if (started && idx == MAX_SECTIONS + 1) {        // end post
            show = planN > 0 && planEndPost;
            x = planEnd.x; y = planEnd.y; z = planEnd.z;
        }
        if (show) m.idt().translate(x, y, z).rotate(Vector3.Y, planT);
        else m.idt().translate(0f, -4000f, 0f).scale(0.0001f, 0.0001f, 0.0001f);
    }

    // ------------------------------------------------------------------ gates snap into fence lines
    private static void gateSnap(Vector3 R) {
        net.osaris.alchemist.d.c best = null;
        float bd = 1.5f, bt = 0;
        for (net.osaris.alchemist.d.c c : near(R.x, R.z, 6f)) {
            if (!"section".equals(role(c)) || Math.abs(c.ak.y - R.y) > 1.5f) continue;
            float[] l = local(c, R.x - c.ak.x, R.z - c.ak.z);
            if (Math.abs(l[0]) > SEC / 2 + 1.0f) continue;
            float d = Math.abs(l[1]);
            if (d < bd) { bd = d; best = c; bt = Math.max(-SEC / 2, Math.min(SEC / 2, l[0])); }
        }
        if (best == null) return;
        R.set(best.ak.x + wx(best, bt, 0), best.ak.y, best.ak.z + wz(best, bt, 0));
        float T = best.ab, cur = net.osaris.alchemist.l.T;
        float diff = Math.abs(wrap((float) Math.toRadians(cur - T)));
        net.osaris.alchemist.l.T = diff > Math.PI / 2 ? T + 180f : T;   // keep the side the player chose
    }

    // ------------------------------------------------------------------ fence / gate collision (thin, follows the gate state)
    private static float lpx, lpz;
    private static boolean lp;
    private static final float BAND = 0.3f;

    private static void guard() {
        net.osaris.alchemist.c.x p = net.osaris.alchemist.u.Z;
        if (p == null || p.aZ || !p.C || p.f_() != null || SEEN.isEmpty()) { lp = false; return; }
        float nx = p.ak.x, nz = p.ak.z;
        if (lp && Math.abs(nx - lpx) + Math.abs(nz - lpz) < 2f && (nx != lpx || nz != lpz)) {
            List<float[]> segs = segments(p, nx, nz);
            if (!segs.isEmpty() && blocked(segs, lpx, lpz, nx, nz)) {
                if (!blocked(segs, lpx, lpz, nx, lpz)) { p.ak.z = lpz; if (p.al != null) p.al.z = 0f; }
                else if (!blocked(segs, lpx, lpz, lpx, nz)) { p.ak.x = lpx; if (p.al != null) p.al.x = 0f; }
                else { p.ak.x = lpx; p.ak.z = lpz; if (p.al != null) { p.al.x = 0f; p.al.z = 0f; } }
            }
        }
        lpx = p.ak.x; lpz = p.ak.z; lp = true;
    }

    /** Wall segments {x0, z0, x1, z1} near the player at the player's height (gate leaves at their current position). */
    private static List<float[]> segments(net.osaris.alchemist.c.x p, float x, float z) {
        List<float[]> out = new ArrayList<>();
        for (net.osaris.alchemist.d.c c : new ArrayList<>(SEEN.keySet())) {
            if (c == null || !placed(c)) continue;
            if (Math.abs(c.ak.x - x) > 12f || Math.abs(c.ak.z - z) > 12f) continue;
            String r = role(c);
            Checkpoint.Spec sp = Checkpoint.spec(r);
            float top = sp != null ? sp.top : isGate(r) ? 2.0f : famTop(fam(c));
            if (top <= 0f) continue;                                          // speed bumps: drive / walk over
            if (sp != null) {
                if (p.ak.y < c.ak.y - 1.5f || p.ak.y > c.ak.y + top + 0.3f) continue;
                for (float[] q : sp.fixed) seg(out, c, q[0], q[1], q[2], q[3]);
                if (swing(c) < 0.5f) for (float[] q : sp.closed) seg(out, c, q[0], q[1], q[2], q[3]);
                else for (float[] q : sp.opened) seg(out, c, q[0], q[1], q[2], q[3]);
                continue;
            }
            if (p.ak.y < c.ak.y - 1.5f || p.ak.y > c.ak.y + top + 0.3f) continue;
            switch (r == null ? "" : r) {
                case "section": seg(out, c, -SEC / 2, 0, SEC / 2, 0); break;
                case "post": case "corner": seg(out, c, 0, 0, 0, 0); break;
                case "walk": {
                    seg(out, c, -WALK_W, 0, -WALK_W, 0); seg(out, c, WALK_W, 0, WALK_W, 0);
                    double a = Math.toRadians(leafAngle(r, c, false));
                    seg(out, c, WALK_HINGE, 0, WALK_HINGE + WALK_LEN * (float) Math.cos(a), -WALK_LEN * (float) Math.sin(a));
                    break;
                }
                case "double": {
                    seg(out, c, -DOUBLE_W, 0, -DOUBLE_W, 0); seg(out, c, DOUBLE_W, 0, DOUBLE_W, 0);
                    double al = Math.toRadians(leafAngle(r, c, false)), ar = Math.toRadians(leafAngle(r, c, true));
                    seg(out, c, -DOUBLE_HINGE, 0, -DOUBLE_HINGE + DOUBLE_LEN * (float) Math.cos(al), -DOUBLE_LEN * (float) Math.sin(al));
                    seg(out, c, DOUBLE_HINGE, 0, DOUBLE_HINGE - DOUBLE_LEN * (float) Math.cos(ar), DOUBLE_LEN * (float) Math.sin(ar));
                    break;
                }
                case "sliding": {
                    seg(out, c, -SLIDE_W, 0, -SLIDE_W, 0); seg(out, c, SLIDE_W, 0, SLIDE_W, 0);
                    float off = -SLIDE_TRAVEL * swing(c);
                    seg(out, c, -SLIDE_HALF + off, SLIDE_Z, SLIDE_HALF + off, SLIDE_Z);
                    break;
                }
                default: break;
            }
        }
        return out;
    }

    private static void seg(List<float[]> out, net.osaris.alchemist.d.c c, float lx0, float lz0, float lx1, float lz1) {
        out.add(new float[]{c.ak.x + wx(c, lx0, lz0), c.ak.z + wz(c, lx0, lz0), c.ak.x + wx(c, lx1, lz1), c.ak.z + wz(c, lx1, lz1)});
    }

    private static float dist(float[] s, float x, float z) {
        float dx = s[2] - s[0], dz = s[3] - s[1];
        float l2 = dx * dx + dz * dz;
        float t = l2 < 1e-6f ? 0f : Math.max(0f, Math.min(1f, ((x - s[0]) * dx + (z - s[1]) * dz) / l2));
        return (float) Math.hypot(x - (s[0] + t * dx), z - (s[1] + t * dz));
    }

    private static float cross(float ax, float az, float bx, float bz) { return ax * bz - az * bx; }

    private static boolean crosses(float[] s, float x0, float z0, float x1, float z1) {
        float rx = x1 - x0, rz = z1 - z0, sx = s[2] - s[0], sz = s[3] - s[1];
        float d = cross(rx, rz, sx, sz);
        if (Math.abs(d) < 1e-7f) return false;
        float t = cross(s[0] - x0, s[1] - z0, sx, sz) / d, u = cross(s[0] - x0, s[1] - z0, rx, rz) / d;
        return t >= 0f && t <= 1f && u >= 0f && u <= 1f;
    }

    private static boolean blocked(List<float[]> segs, float ox, float oz, float nx, float nz) {
        for (float[] s : segs) {
            if (crosses(s, ox, oz, nx, nz)) return true;
            float dn = dist(s, nx, nz);
            if (dn < BAND && dn < dist(s, ox, oz) - 1e-4f) return true;    // moving deeper into the band
        }
        return false;
    }
}
