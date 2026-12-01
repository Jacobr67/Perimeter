package edenmod.mods.perimeter;

import edenmod.api.EdenMod;
import edenmod.api.ModApi;

import java.io.File;
import java.util.Arrays;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Entry point of the Perimeter mod (mod.json "entrypoint"): fence sections placed like conveyors, end / corner posts,
 * and three animated gates. All behaviour is in this jar; the loader only forwards generic game events (edenmod.api.EdenMod).
 * Our pieces use the generic hooked behaviour id 35; pieces that are not ours are left alone (false / no-op).
 */
public final class PerimeterMod implements EdenMod {
    static final String ID = "perimeter";
    /** descriptor uid -> role (from the descriptor file name): section, post, corner, walk, double, sliding, preview. */
    private static final Map<Integer, String> ROLES = new ConcurrentHashMap<>();
    /** descriptor uid -> fence family (file name prefix: fence, tall, wall, plinth, barbed, razor, rail; gates: gate) */
    private static final Map<Integer, String> FAMS = new ConcurrentHashMap<>();
    private static final Map<String, Integer> UIDS = new ConcurrentHashMap<>();
    /** fence families in menu order (0.2.0); "fence" = the original 0.1.x fence */
    static final java.util.List<String> FAMILIES = java.util.Collections.synchronizedList(new java.util.ArrayList<>());

    static String role(int uid) { return ROLES.get(uid); }
    static String family(int uid) { String f = FAMS.get(uid); return f == null ? "fence" : f; }
    static int uid(String role) { return uid(role, "fence"); }
    /** uid of a role in a family; corner falls back to the family's post (new families have one post for ends and corners) */
    static int uid(String role, String fam) {
        Integer u = UIDS.get(role + "|" + fam);
        if (u == null && "corner".equals(role)) u = UIDS.get("post|" + fam);
        return u == null ? 0 : u;
    }

    /** Perimeter's 240 models need the bigger mesh buffer of loader 0.7.2; older loaders silently drop pieces. */
    private static void checkLoader() {
        try {
            String[] v = ModApi.loaderVersion().split("\\.");
            int n = Integer.parseInt(v[0]) * 10000 + Integer.parseInt(v[1]) * 100 + Integer.parseInt(v[2].replaceAll("\\D.*", ""));
            if (n < 702) ModApi.warn(ID, "Perimeter needs Eden Mod Loader 0.7.2 or newer (this is " + ModApi.loaderVersion() + "); many pieces will be missing from the build menu. Update EdenModLoader.jar.");
        } catch (Throwable t) { ModApi.warn(ID, "could not read the loader version; Perimeter needs Eden Mod Loader 0.7.2 or newer"); }
    }

    @Override
    public void onDescriptorsLoaded() {
        checkLoader();
        File dir = ModApi.modFolder(ID);
        File[] files = dir == null ? null : new File(dir, "data/descriptors").listFiles((d, n) -> n.toLowerCase().endsWith(".json"));
        if (files == null) return;
        Arrays.sort(files);
        for (File f : files) {
            String base = f.getName().substring(0, f.getName().length() - 5).toLowerCase();
            Integer uid = ModApi.descriptorUid(ID, base);
            if (uid == null) continue;
            String role = base.startsWith("cp-") ? base.substring(3) : base.contains("preview") ? "preview" : base.contains("section") ? "section" : base.contains("corner") ? "corner"
                    : base.contains("post") ? "post" : base.contains("walk") ? "walk" : base.contains("double") ? "double"
                    : base.contains("slid") ? "sliding" : null;
            if (role == null) continue;
            int dash = base.indexOf('-');
            String fam = base.startsWith("cp-") ? "cp" : dash > 0 ? base.substring(0, dash) : "fence";
            FAMS.put(uid, fam);
            if (!role.equals(ROLES.put(uid, role))) ModApi.log(ID, base + " -> role " + role + " / " + fam + " (uid " + uid + ")");
            UIDS.put(role, UIDS.getOrDefault(role, uid));
            UIDS.put(role + "|" + fam, uid);
            if ("section".equals(role) && !FAMILIES.contains(fam)) FAMILIES.add(fam);
        }
    }

    @Override public void onFrame() { PerimeterMenu.tabBar(); if (!ROLES.isEmpty()) PerimeterLogic.frame(); }

    @Override public void onBuildMenu(java.util.List<Object> menu) { PerimeterMenu.move(menu); }

    @Override
    public boolean onPieceUse(int behaviourId, Object behaviour, Object part, Object user) {
        return behaviourId == ModApi.BEHAVIOUR_ELEVATOR && !ROLES.isEmpty() && PerimeterLogic.onUse(part, user);
    }

    @Override
    public void onPieceUpdate(int behaviourId, Object behaviour, Object part) {
        if (behaviourId == ModApi.BEHAVIOUR_ELEVATOR && !ROLES.isEmpty()) PerimeterLogic.tick(part);
    }

    @Override
    public void onPieceMatrix(int behaviourId, Object behaviour, Object part, Object matrix) {
        if (behaviourId == ModApi.BEHAVIOUR_ELEVATOR && !ROLES.isEmpty()) PerimeterLogic.matrix(part, matrix);
    }

    @Override public void onPlacementTarget() { if (!ROLES.isEmpty()) PerimeterLogic.placement(); }
}
