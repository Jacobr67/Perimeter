PERIMETER 0.6.2 - fences, gates and checkpoints, a mod for the Eden Mod Loader (EdenMods)
=========================================================================================
Unofficial community project for Eden Crafters. Not affiliated with, endorsed by or supported by Osaris Games. Singleplayer only.
Made for the game build installed on 2026-11-30 (v1.11). After a game update it stays off until
it is updated.

REQUIREMENTS
- Eden Mod Loader 0.7.2 or newer (loader API 2), installed in C:\EdenMods and started through Steam
  with the loader's launch option (see the loader's README). With 0.7.0 / 0.7.1 the mod still runs, but
  the game's model buffer is too small for all of its models, so only part of the pieces show up.

INSTALL
1. Close the game.
2. For the regular 1.11 game, copy the `perimeter` folder into C:\EdenMods\mods\ so it lands at
   C:\EdenMods\mods\perimeter.
3. For the Steam 1.11d beta, copy the beta `perimeter` folder into C:\EdenMods [BETA]\mods\.
4. Start the game with EdenModLoader 0.9.6 or newer. C:\EdenMods\logs\status.txt (or the beta
   folder's logs) should list "Perimeter 0.6.2 ... OK".
Uninstall: delete the `perimeter` folder (placed pieces then show as "Missing item"; switching
the mod OFF with F8 instead keeps them safe).

WHERE
Build menu > "Perimeter" - its own tab at the end of the tab bar (after Vehicles). Click it to jump to
the Perimeter part of the menu, which has nine sections: Fences & Gates, Access, Road, Barriers & Props,
Military, Signs & Markings, Interior & Decor, Lights & Control, Ladders & Beams.

PIECES AND COSTS (copied from the game's own fence pieces when the menu loads)
- Fence Section (2 m)          = Fence 02 cost (2 Iron Rod)
- Fence End Post               = half of Fence 02 (1 Iron Rod)
- Fence Corner Post            = half of Fence 02 (1 Iron Rod)
- Walk Gate (2.5 m)            = Fence 01 cost (4 Iron Rod)
- Vehicle Double Gate (6.4 m)  = Roof Fence x3 (6 Iron Plate + 6 Cement)
- Sliding Gate (5 m opening)   = Roof Fence x2.5 (5 Iron Plate + 5 Cement)
Fence types (0.2.0) - each has a section and one post (used for ends and corners):
- Tall Fence (3 m welded mesh)     section = Fence 01 (4 Iron Rod),       post = Fence 02 (2 Iron Rod)
- Concrete Wall (2.4 m panels)     section = Living Compartment Wall x4 (4 Cement), pillar x2 (2 Cement)
- Concrete Base Fence (concrete    section = Roof Fence x1.5 (3 Iron Plate + 3 Cement),
  plinth + steel bars, 2 m)        post = Roof Fence (2 Iron Plate + 2 Cement)
- Barbed Wire Fence (4 strands)    section = Fence 02 (2 Iron Rod),       post = half (1 Iron Rod)
- Razor Wire Fence (2.2 m mesh +   section = Fence 01 x1.5 (6 Iron Rod),  post = half of Fence 01
  concertina coil on top)                                                  (2 Iron Rod)
- Low Rail Fence (1 m)             section = half of Fence 02 (1 Iron Rod), post = 1 Iron Rod
- Chain-Link Fence (2 m, 0.6.0)    section = Fence 02 (2 Iron Rod),       post = half (1 Iron Rod)
- Wooden Fence (1.4 m planks, 0.6.0) section = Fence 02 (2 Iron Rod),     post = half (1 Iron Rod)
The amounts above are for the current game build; the mod always uses whatever those game pieces
cost, and they unlock together with them.

PLACING FENCES (like conveyors) - the same for every fence type
- Hold a fence section (any type) and click where the fence should start, then click where it should end. A
  straight run of 2 m sections is built between the two points, with an End Post at the start.
- The direction snaps in 15 degree steps (the conveyor angle snap) and the length to whole
  sections, unless you end on an existing post, gate post or fence end: then it ends exactly
  there.
- Keep clicking to continue from the last point. Where the run turns a Corner Post is placed.
- The other mouse button (or switching to another item) finishes the run and puts an End Post
  on the open end. Ending a run on an existing post / gate / fence closes it automatically.
- Starting or ending on the end of an existing fence adds a Corner Post there (T-junction).
- Runs follow the ground. Up to 32 sections (64 m) per click. The whole run is checked against
  your inventory before anything is built; then every piece is charged its normal cost.
- Posts can also be placed one by one from the menu.
- The run uses the posts of the type you are holding. A run can start or end on any other
  type's post or fence end, so types can be joined (e.g. a concrete wall that becomes a razor
  wire fence).

REMOVING A WHOLE FENCE RUN
- Hold Shift while you deconstruct a Fence Section or post (the same modifier the game uses to
  remove a whole conveyor). When that piece is gone, the whole connected run goes with it:
  every section and post joined end to end, around corners and junctions. Each piece is removed
  the normal way, so you get the normal refund for every piece.
- A run is one fence type: it stops where a different fence type joins (that part stays; Shift-
  deconstruct it separately) and at gates; gates are never removed this way. Shift-deconstructing a gate removes only
  that gate. At most 512 pieces per run.
- Without Shift, deconstructing removes one piece as before.

GATES
- Use (interact with) a gate to open it, use it again to close it. You can aim anywhere on the
  gate leaf, also between the bars, open or closed.
- Fence sections and posts are not usable (no "Use" prompt); you can still deconstruct them.
- Walk Gate: swings 90 degrees away from you. Double Gate: both leaves swing away from you.
  Sliding Gate: slides to the left along its track (keep about 5.5 m free on that side).
- Closed gates block you; open gates let you through. Fence posts and sections block too.
- Place a gate close to an existing fence section and it lines up with it (rotate it to flip
  the side). Easiest: place the gate first, then draw the fence up to the gate posts - runs snap
  to the gate posts.

CHECKPOINT PACK (0.3.0)
Costs are copied from the game piece named in brackets (EP = Electric Panel: 1 Iron Plate +
1 Cement + 2 Cable; ID = Interior Door: 1 Iron Plate + 1 Cement + 2 Gear; amounts for the
current game build).
Access (use = open / close; the pieces open towards nothing - you just walk through):
- Ticket Gate (Flaps)       metro gate, glass flaps slide into the cabinets, closes by itself after 4 s   EP x2
- Ticket Gate (Paddles)     tall glass paddles swing away from you, closes after 4 s                      EP x2
- Tripod Turnstile          use: the arms turn 120 degrees, you can pass for 2.5 s                        ID x2
- Full-Height Turnstile     use: the rotor turns 120 degrees, you can pass for 3 s                        ID x3
- Metal Detector Arch       beeps and flashes red when you walk through it (no use needed)                EP x3
Road:
- Boom Barrier (5 m arm)    arm lifts up                                                                    ID x2
- Swing Barrier (4 m)       pipe barrier swings away from you                                               ID x1
- Crash Beam Barrier        heavy beam between two posts rises up                                           ID x3
- Rising Bollards (3)       sink into the road (vehicles can pass); people can always walk between them    ID x3
- Road Blocker (3.4 m)      steel wedge plate rises out of the road / lies flush                            ID x4
- Spike Strip               rolls out 2.4 m from its reel / back in (decorative, no tyre damage)           Fence 02 x2 (4 Iron Rod)
- Speed Bump (run, 2 m)     placed like fences, see below                                                   Living Compartment Wall (1 Cement)
Barriers & props:
- Jersey Barrier (run, 2 m)        Living Compartment Wall x3 (3 Cement)
- Water-Filled Barrier (run, 2 m)  half a Roof Fence (1 Iron Plate + 1 Cement)
- Sandbag Wall (run, 2 m)          Living Compartment Wall x2 (2 Cement)
- Hesco Barrier (run, 2 m)         Roof Fence (2 Iron Plate + 2 Cement)
- Sawhorse Barricade               Fence 02 (2 Iron Rod)
- Roadblock                        Living Compartment Wall x4 (4 Cement)
- Czech Hedgehog                   Exterior Stairs (2 Iron Beam + 6 Iron Rod)
- Traffic Cone                     half a Fence 02 (1 Iron Rod)
- Guard Booth                      Platform 2.5 x2 (4 Concrete + 4 Iron Plate)
- Vehicle Height Bar               Roof Fence x2 (4 Iron Plate + 4 Cement)
- Container Barrier (6.1 m)        Roof Fence x4 (8 Iron Plate + 8 Cement)
- Queue Barrier                    Fence 02 (2 Iron Rod)
- Concrete Planter                 Living Compartment Wall x3 (3 Cement)
- Flagpole (flag in your building colour, waves gently)   Fence 02 (2 Iron Rod)
Lights & control (use = on / off):
- Traffic Light     red / green. Follows the nearest gate or barrier within 15 m by itself
                    (green = open). With no gate nearby, use it to switch red / green.   EP
- Street Lamp       real light, 6 m                                                       Exterior Lamp
- Bollard Lamp      real light, knee high                                                 EP
- Floodlight Mast   two real floodlights, 6 m                                             EP x2
- CCTV Camera       on: sweeps left / right, red light on                                 EP
- Warning Beacon    on: rotating amber beacon with light                                  EP
- Control Panel     opens / closes gates and barriers remotely (see below)                EP
- Card Reader       works exactly like the Control Panel                                  EP

CHECKPOINT PACK, STAGE 2 (0.4.0)
Costs: EP = Electric Panel (1 Iron Plate + 1 Cement + 2 Cable), ID = Interior Door (1 Iron Plate +
1 Cement + 2 Gear), RF = Roof Fence (2 Iron Plate + 2 Cement), LW = Living Compartment Wall (1 Cement),
F2 = Fence 02 (2 Iron Rod), P2.5 = Platform 2.5 (2 Concrete + 2 Iron Plate). Halves round up.
Access (use = open / close, can be linked to a Control Panel unless noted):
- Roller Shutter Door (4 x 3.5 m opening)   rolls up into its box; closed it blocks vehicles too     ID x3
- Revolving Door                            use: the wings turn a quarter, pass within 3 s             ID x3
- Security Airlock                          two sliding doors, only one is ever open; use switches     ID x4
                                            which one (green lamp = that door is open)
- Vault Door (4 m wall, 2.4 m round door)   swings slowly open towards the front                      Wall Cache x2 (2 Reinforced Frame + 2 Cement)
- Prison Bar Door                           sliding bar door next to a fixed bar section              ID x2
- X-Ray Baggage Scanner                     on: monitor lights up, a suitcase rides along the belt    EP x4
- Body Scanner                              beeps and flashes red when you walk through (no use)      EP x3
- Security Glass Counter                    static                                                     RF x2
- Inspection Hatch (floor, 1 m)             use: lid opens / closes                                   Door (1 Iron Plate + 1 Cement)
Road:
- Truck Weighbridge (3 x 8 m)   drive over it (no collision)                       P2.5 x3
- Under-Vehicle Scanner         drive-over ramp with two posts                     EP x2
- Rumble Strips (run, 2 m)      drive over them                                    LW (1 Cement)
- Fixed Bollard                                                                    F2
- Tyre Stack Barricade                                                             F2
- Car Wash Gate                 use: brushes spin (vehicles pass through)          ID x3
- Toll Booth                    booth on an island, 8 m two-lane canopy            P2.5 x3
- Parking Pay Machine                                                              EP
Military:
- Armored Bunker (3 x 3 m, firing slits, door opening at the back)   LW x10 (10 Cement)
- Sandbag Nest (ring, empty mount, decor)                            LW x4
- Camouflage Net (4 x 4 m)                                            F2 x2
- Checkpoint Container (windows, door opening at the back)            RF x4
- Steel Plate Wall (run, 2 m, 2.5 m high)                              RF
- Minefield Tape (run, 2 m, no collision)                              1 Iron Rod
- Radar Mast (7 m)               use: antenna turns                     EP x3
Signs & Markings: STOP, No Entry, Staff Only, Height Limit (4.4 m), Weight Limit (20 t),
  Minefield (MINES / DANGER) - F2 each; Floor Line (run, 2 m, flat) and Floor Arrow - 1 Cement each.
Interior & Decor (static unless noted): Ticket Machine (EP x2), Departure Board (EP x2), Baggage
  Carousel (ID x2), Gate Desk (EP), Waiting Bench (F2), Lockers (Door x2), Info Desk (LW x2), Customs
  Table (F2 x2), Escalator (walk up / down it; it does not move you; Exterior Stairs x2 = 4 Iron Beam + 12 Iron Rod),
  Glass Wall (run, 2 m; RF), PA Speaker Mast (EP), Cable Tray (half EP), Fire Extinguisher Cabinet and
  First Aid Station (1 Iron Rod each; place against a wall), Coffee Machine (EP), Desk with Monitors
  (EP), Filing Cabinets (F2), Clock (shows your PC's real time; 1 Iron Rod).
Barriers & Props: Windsock (always swinging; F2).
Lights & Control:
- Siren          use: on / off; wails (its own siren sound, see SIREN SOUND) and its red lamp turns; can be on a panel   EP x2
- Hand Scanner   works exactly like the Control Panel                                                       EP
Tripod Turnstile (changed): the hub is turned 90 degrees - one arm straight across the lane and two arms
angled down.

CHECKPOINT PACK, STAGE 3 (0.5.0) - the last seven
- Face Scanner Gate (Access)            glass flaps open, face screens turn green; closes after 4 s;
                                        panel-linkable                                         EP x3
- Removable Bollards (Road)             use: the 3 bollards are lifted out of their sockets (the
                                        sockets stay, vehicles pass); use again to put them back  ID x2
- Pedestrian / Bike Swing Barrier (Road) 1.6 m waist-high arm swings away from you; panel-linkable ID x1
- Moving Walkway (Interior & Decor)     6 m. Use: on / off. While on, the pallets move and it really
                                        CARRIES YOU towards its front (yellow-edged exit) while you
                                        stand on it (1.2 m/s). One direction; rotate it to reverse. ID x3
- Departure Board                       now has a scrolling news ticker under the timetable.
- Trench Section (Military, run, 2 m)   two timber-and-sandbag parapets with a duckboard walkway
                                        between them (about 0.9 m usable width)                  LW x3
- Anti-Tank Ditch (Military, run, 2 m)  V channel between two 1.4 m earth berms; the berms block
                                        vehicles                                                  LW x4
  Trench and ditch are built up above the ground: building pieces cannot dig into the terrain.

0.6.0 - 39 NEW PIECES (150 in total)
Costs as above; Door = 1 Iron Plate + 1 Cement; Exterior Lamp = the game's Exterior Lamp cost.
"Panel" = can be linked to a Control Panel / Card Reader / Hand Scanner.
Fences & Gates (the gates open away from you, like the other gates; panel):
- Chain-Link Fence section + post, Wooden Fence section + post (fence types, see costs above)
- Wooden Ranch Gate (3.6 m, five-bar timber)                     F2 x2
- Chain-Link Gate (1.5 m walk gate)                              Fence 01 (4 Iron Rod)
- Ornamental Iron Gate (3.6 m double, stone pillars)             RF x3
- Bi-Folding Gate (4.8 m; each side folds in two to the front)   RF x3
Military:
- Watchtower (4.5 m platform, roof, ladder - the ladder is decor)  Exterior Stairs x3
- Generator (use: on / off, green lamp; decor, no power)           EP x3
- Fuel Tank (3.2 m)                                                RF x2
- Wooden Crates / Pallet Stack / Ammo Crates                       F2 / 1 Iron Rod / F2
- Radio Station (desk with radios; use: on / off)                  EP x2
- Antenna Mast (10 m, guyed)                                       F2 x2
- Satellite Dish                                                   EP x2
- Helipad Marking (12 m, flat - walk / drive over it)              LW
Road:
- Ticket Barrier (boom + ticket dispenser; lifts, closes after 8 s; panel)   ID x2
- Traffic Barrel, Delineator Post (no collision)                   1 Iron Rod each
- Traffic Mirror (3 m pole), Fire Hydrant                          F2 each
- Bollard Chain (run, 2 m)                                         1 Iron Rod
Barriers & Props:
- Jersey Barrier with Fence (run, 2 m, 2.4 m high)                 LW x4
- Portable Toilet (use: door opens / closes; you can step inside)  Door
- Concrete Blocks (three interlocking 1.6 m blocks)                LW x3
Access:
- Platform Screen Doors (4 m glass wall, pair of sliding doors; panel)  Door x2
- Ticket Validator                                                 EP
Interior & Decor:
- Luggage Trolleys, Trash Bins                                     F2 / 1 Iron Rod
- Vending Machine                                                  EP x2
- Emergency Phone (SOS pillar), Intercom Post (waist-high drive-up post with grille, button and
  camera - not the tall PA mast)                                   EP each
- Platform Edge (run, 2 m, flat white line + yellow tactile strip) 1 Cement
Lights & Control (use = on / off, real light where noted):
- Searchlight Tower (6 m lattice): on = real light, the searchlight sweeps left / right   Exterior Lamp x3
- Mobile Floodlight Trailer (5.5 m mast, three lamps, real light)  EP x3
- Runway Edge Light (real light, amber)                            half an Exterior Lamp
- CCTV Dome Camera (3 m pole; red light on)                        EP
Runs (chain-link, wooden, jersey + fence, bollard chain, platform edge) are placed like fences and
removed with Shift + deconstruct like the others.

0.6.1 - LADDERS, FLOOR BEAMS, MORE FENCES, BIG SIGNS AND END POSTS (165 pieces in total)
These are the game's own unlisted pieces (and two editable signs) that used to be in the separate
"Detail Parts" mod; they now live in Perimeter. Costs are copied from the game piece in brackets
and they unlock together with it.
- Fences & Gates: Fence 03, Fence (decorated), Wall Railing 11              (Fence 01)
- Ladders & Beams: Wall Ladder 01, Wall Ladder 02, Long Wall Ladder          (Stairs)
  - the ladders are decorative: you cannot climb them (same as before).
- Ladders & Beams: Floor Beam 1, Floor Beam 2, Floor Beam 3                   (Beam 09S)
- Signs & Markings: Editable Sign (Large, 2x) and Editable Sign (Huge, 3x)     (Sign)
Ladders, fences, beams and signs you already placed with Detail Parts stay exactly as they are.

Run end posts: Bollard Chain, Minefield Tape, Steel Plate Wall and Glass Wall runs now finish with a
bollard / stake / post at the open end too, so the chain or tape never hangs in the air. The tool places
it automatically when you finish the run (each piece already carries the post at its start). They are
also in the menu to place by hand: Bollard Chain Post (Road), Minefield Tape Stake and Steel Plate Wall
Post (Military), Glass Wall Post (Interior & Decor) - each costs half a section (at least 1 of each).

SIREN SOUND (0.6.1)
A switched-on Siren now plays its own wailing siren sound (a rising and falling wail, made for this
mod) in a seamless loop. It is positional: loud next to the siren, fading with distance and gone at
about 40 m, panned to the side it is on, and it follows the game's sound volume. It stops as soon
as the siren is switched off, removed, or you walk out of range.

CONTROL PANEL / CARD READER / HAND SCANNER - linking
- Use the panel: all linked pieces open (if any of them is closed), or close (if all are open).
- The first time a panel with no links is used, it links itself to the nearest gate or barrier
  within 30 m. That is enough for a simple boom + panel.
- Pairing: Shift + use the panel. For 30 s, every gate, barrier, light or camera you use is
  linked to the panel (use it again to unlink; you get a message each time). Shift + use the
  panel again (or wait 30 s) to finish. A panel can control any number of pieces, and a piece
  can be on several panels. Traffic lights follow their barrier automatically.
- Links are saved in C:\EdenMods\data\perimeter-links.txt (by position). Moving a piece means
  linking it again.

COLLISION AND VEHICLES
- Closed gates, booms, crash beams, raised bollards / road blocker, jersey, sandbag, hesco,
  water barriers, container, roadblock, planter etc. block you and vehicles; open ones let you
  through.
- Ticket gates and turnstiles block people while closed (the mod stops you at the gate line),
  and do not block vehicles.
- Speed bumps and traffic cones have no collision at all, so vehicles and people drive / walk
  straight over them (the game has no ramp physics for buildings, so there is no jolt - it is a
  visual speed bump). Place speed bumps across the road like a fence run. Aim at them to
  deconstruct as usual.

CHANGES
- 0.6.2: all 165 pieces in one "Perimeter" tab of the build menu with nine sections (they used to sit
  under Foundations).
- 0.6.1: custom looping siren sound with distance fade and left / right panning; ladders, floor
  beams, Fence 03, decorated fence, Wall Railing 11 and the large / huge editable signs moved in from
  the old Detail Parts mod (new "Ladders & Beams" section). Detail Parts is no longer needed.
  Bollard chain, minefield tape, steel plate wall and glass wall runs end with a post / stake (4 new
  post pieces). Closed, solid-looking ends and sides: the fuel tank ends, the searchlight drum, the CCTV
  dome, the MG nest sandbags, speed bumps, trench posts, traffic mirror rim, hydrant / trolley / trailer
  wheels and all thin bars and rods are now visible from every side.
- 0.6.0: 39 new pieces (150 in total): chain-link and wooden fences, ranch / chain-link / ornamental /
  bi-folding gates, jersey barrier with fence, watchtower, searchlight tower, generator, fuel tank,
  crates, pallets, ammo crates, radio station, antenna mast, satellite dish, helipad, runway light,
  traffic barrel, delineator, bollard chain, ticket barrier, traffic mirror, floodlight trailer,
  fire hydrant, platform screen doors, ticket validator, luggage trolleys, vending machine, trash
  bins, platform edge, emergency phone, CCTV dome, portable toilet, intercom post, concrete blocks.
  Fixes: all glass is now see-through (glass wall, glass counter, ticket / face gate flaps, paddles,
  airlock, booth and container windows, revolving door, escalator and walkway balustrades, screen
  doors, vending machine and more); the escalator, moving walkway, weighbridge, helipad and platform
  edge are walkable (you no longer fall through the escalator - walk up and down it); floor arrows,
  floor lines, helipad and platform edge sit 3 cm above the ground instead of 1.2 cm.
  Missing pieces: with loader 0.7.1 only about half the pieces appeared (53 visible) because the game's
  shared model buffer was full - see the loader 0.7.2 notes. Needs loader 0.7.2.
- 0.5.0: face scanner gate, removable bollards, pedestrian / bike swing barrier, moving walkway that
  carries you, scrolling ticker on the departure board, trench and anti-tank ditch runs. That
  completes the checkpoint idea list.
- 0.4.0: Checkpoint stage 2 - 53 new pieces: roller shutter, revolving door, security airlock,
  vault door, prison bar door, X-ray scanner with conveyor, body scanner, hand scanner, siren, radar,
  signs, minefield tape, military, road, airport and office pieces (see above). Tripod turnstile hub
  turned 90 degrees (one arm across, two angled down). Three new Checkpoint sections.
- 0.3.0: Checkpoint pack - 35 new pieces in four Checkpoint sections: ticket gates, turnstiles,
  metal detector, boom / swing / crash-beam barriers, rising bollards, road blocker, spike strip,
  run-placed jersey / water / sandbag / hesco barriers and speed bumps, working lights, traffic
  light, CCTV camera, beacon, control panel and card reader with remote linking, and props.
- 0.2.0: six new fence types (tall, concrete wall, concrete base, barbed wire, razor wire, low
  rail), all placed like conveyors, with Shift whole-run removal per type.
- 0.1.2: aim anywhere on a gate (also between the bars) to use it; fences no longer show a "Use"
  prompt.
- 0.1.1: gates open and close again (one use was counted twice and cancelled itself out);
  Shift + deconstruct removes a whole fence run.

NOTES
- With the mod switched OFF (F8) the pieces stay, the fence tool places single sections, and
  gates don't open.
- If the game is closed in the middle of a run, the End Post of the open end is not placed;
  place one by hand.
