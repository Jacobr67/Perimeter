package edenmod.mods.perimeter;

import edenmod.api.ModApi;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * 0.6.2: Perimeter gets its own build menu tab. The game's build menu is one scrolling list: tab rows (kind 11, with a
 * tab index) and section headers (kind 12) followed by their pieces; the tab bar at the top (fi.a: label + code 10..18)
 * scrolls the list to the tab row with index code - 10. The loader adds our sections from menu.json (Foundations tab);
 * here they are moved, unchanged, under a new "Perimeter" tab row at the end of the list, and a "Perimeter" button is
 * appended to the tab bar. Only the menu changes: pieces, descriptors and uids are untouched (saves are not affected).
 */
final class PerimeterMenu {
    static final String TAB = "Perimeter";
    static final int TAB_INDEX = 6;                      // 7th tab: the game's arrays for tabs hold 10 entries, codes 10..18
    private static final String CP = "Checkpoint: ";
    /** our section headers, in menu order (titles as in menu.json) */
    static final List<String> SECTIONS = Arrays.asList("Fences & Gates", CP + "Access", CP + "Road", CP + "Barriers & Props",
            CP + "Military", CP + "Signs & Markings", CP + "Interior & Decor", CP + "Lights & Control", "Ladders & Beams");
    static volatile boolean tabReady;                    // the Perimeter tab row exists in the build menu
    private static int barErrors;

    private PerimeterMenu() {}

    private static boolean isTab(net.osaris.alchemist.b.f o) { return o != null && o.dp == 11; }
    private static boolean isHeader(net.osaris.alchemist.b.f o) { return o != null && o.dp == 12; }

    static void move(List<Object> menu) {
        try {
            menu.removeIf(o -> o instanceof net.osaris.alchemist.b.f && isTab((net.osaris.alchemist.b.f) o) && TAB.equals(((net.osaris.alchemist.b.f) o).ev));
            tabReady = false;
            List<Object> block = new ArrayList<>();
            int pieces = 0;
            for (String title : SECTIONS) {
                int i = 0;
                for (; i < menu.size(); i++) {
                    Object o = menu.get(i);
                    if (o instanceof net.osaris.alchemist.b.f && isHeader((net.osaris.alchemist.b.f) o) && title.equalsIgnoreCase(((net.osaris.alchemist.b.f) o).ev)) break;
                }
                if (i >= menu.size()) { ModApi.warn(PerimeterMod.ID, "menu section '" + title + "' not found, not moved"); continue; }
                int end = i + 1;
                while (end < menu.size()) {
                    Object o = menu.get(end);
                    if (o instanceof net.osaris.alchemist.b.f && (isHeader((net.osaris.alchemist.b.f) o) || isTab((net.osaris.alchemist.b.f) o))) break;
                    end++;
                }
                List<Object> sec = new ArrayList<>(menu.subList(i, end));
                menu.subList(i, end).clear();
                net.osaris.alchemist.b.f h = (net.osaris.alchemist.b.f) sec.get(0);
                if (h.ev != null && h.ev.startsWith(CP)) h.ev = h.ev.substring(CP.length());     // "Checkpoint: Road" -> "Road"
                pieces += sec.size() - 1;
                block.addAll(sec);
            }
            if (block.isEmpty()) return;                          // mod switched off: no sections, no tab
            java.lang.reflect.Constructor<net.osaris.alchemist.b.f> c =
                    net.osaris.alchemist.b.f.class.getDeclaredConstructor(String.class, int.class);
            c.setAccessible(true);
            block.add(0, c.newInstance(TAB, TAB_INDEX));
            int at = menu.size();                                  // at the end, before the developer-only Admin tab if present
            for (int i = 0; i < menu.size(); i++) {
                Object o = menu.get(i);
                if (o instanceof net.osaris.alchemist.b.f && isTab((net.osaris.alchemist.b.f) o) && ((net.osaris.alchemist.b.f) o).dq >= TAB_INDEX) { at = i; break; }
            }
            menu.addAll(at, block);
            tabReady = true;
            ModApi.log(PerimeterMod.ID, "build menu: own tab '" + TAB + "' with " + (block.size() - 1 - pieces) + " sections and " + pieces + " pieces");
        } catch (Throwable t) {
            ModApi.warn(PerimeterMod.ID, "could not create the Perimeter build menu tab (sections stay under Foundations): " + t);
        }
    }

    private static int frames;
    /** about once a second: the loader rebuilds its part of the menu when a mod is switched on / off in the mod menu
     *  (F8) without calling onBuildMenu, which puts our sections back under Foundations; move them again / drop the tab. */
    static void check() {
        if (++frames % 60 != 0) return;
        try {
            java.util.ArrayList<net.osaris.alchemist.b.f> menu = net.osaris.alchemist.b.f.cH;
            if (menu == null || menu.isEmpty()) return;
            int tab = -1, first = -1;
            for (int i = 0; i < menu.size(); i++) {
                net.osaris.alchemist.b.f o = menu.get(i);
                if (o == null) continue;
                if (tab < 0 && isTab(o) && TAB.equals(o.ev)) tab = i;
                if (first < 0 && isHeader(o) && SECTIONS.get(0).equalsIgnoreCase(o.ev)) first = i;
            }
            if (first >= 0 && (tab < 0 || first < tab)) { @SuppressWarnings("unchecked") List<Object> l = (List<Object>) (List<?>) menu; move(l); }
            else if (first < 0 && tab >= 0) { menu.remove(tab); tabReady = false; }
        } catch (Throwable t) {
            if (barErrors++ < 3) ModApi.warn(PerimeterMod.ID, "menu check: " + t);
        }
    }

    /** every frame: while the build menu tab bar is the normal one (6 tabs), append our tab button (code 16 -> tab index 6) */
    static void tabBar() {
        check();
        if (barErrors > 3) return;
        try {
            java.util.ArrayList<net.osaris.alchemist.i.fj> bar = net.osaris.alchemist.i.fi.a;
            if (net.osaris.alchemist.i.fi.k != net.osaris.alchemist.i.fi.l) return;
            if (!tabReady) {                                   // tab gone (mod switched off): drop our button
                if (bar.size() == 7 && bar.get(6) != null && bar.get(6).c == 10 + TAB_INDEX) bar.remove(6);
                return;
            }
            if (bar.size() != 6) return;
            net.osaris.alchemist.i.fi.a(TAB, null, 10 + TAB_INDEX);
        } catch (Throwable t) {
            barErrors++;
            ModApi.warn(PerimeterMod.ID, "tab bar: " + t);
        }
    }
}
