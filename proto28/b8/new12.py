# 公式レシピの追加12個（12/25 22:42 に採用：17・18・19・20・21・22・25・29・31・32・36・43番）の部品シートの中身
# [キー, [上の横長の部品, 左1, 右1, 左2, 右2, 左3, 右3] の名前, 上, 1段, 2段, 3段]（英語は Gemini への注文文）
HEAD=("The attached image shows the art style I need: hand-painted paper-cut pieces for a pop-up picture book (soft matte gouache texture, gentle layered-paper shading, rounded friendly shapes, "
 "muted palette of cream, tan, gold, navy and slate blue; the example sheets show separate pieces on a flat green background). Create ONE new image, 9:16 portrait: a parts sheet in exactly this style. "
 "Background: perfectly flat pure chroma-key green #00FF00 with no shadows or gradients. Exactly 7 separate objects, complete and uncropped, not touching each other or the edges, with clear green gaps between them. "
 "Layout: ONE wide object across the top, then SIX objects of similar size in a grid of 2 columns and 3 rows. ")
NEXT=("Next parts sheet: exactly the same art style, the same flat #00FF00 background and the same layout rules as before (ONE wide object across the top, then SIX objects in a grid of 2 columns and 3 rows; "
 "exactly 7 separate complete objects, nothing touching, clear green gaps). ")
TAIL=" Rules: no people, no hands, no faces, no text or letters, no logos, no shadows on the background. Never use green, teal or yellow-green inside any object (plants are painted in navy, slate blue or tan)."
S={
 'lull':(['lull_cradle','lull_mobile','lull_musicbox','lull_bear','lull_lamp','lull_blanket','lull_heart'],
  "a wooden rocking cradle seen from the side, empty, with a cream quilted blanket draped over its edge and a small pillow",
  "left: a nursery mobile with hanging felt clouds, stars and a small crescent; right: a wooden music box with an open lid and a small brass crank",
  "left: a soft teddy bear sitting, cream and tan; right: a small bedside night-light lamp with a warm glowing shade",
  "left: a neatly folded knitted baby blanket tied with a ribbon; right: a heart-shaped soft cushion in dusty rose"),
 'cut':(['cut_basin','cut_mirror','cut_scissors','cut_spray','cut_wagon','cut_cape','cut_dryer'],
  "a hair-salon shampoo station seen from the side: a reclining salon chair joined to a white ceramic wash basin with a hand shower, on a wooden base",
  "left: an oval standing mirror with a wooden frame on a small stand; right: a pair of hairdressing scissors crossed with a wooden comb",
  "left: a glass hair-mist spray bottle with a brass nozzle; right: a small salon trolley with two trays holding brushes, clips and curlers",
  "left: a folded navy cutting cape with cream trim hanging on a wooden hanger; right: a hair dryer with a round diffuser, cream and navy"),
 'shave':(['shave_stand','shave_brush','shave_bowl','shave_razor','shave_electric','shave_lotion','shave_towel'],
  "a wide marble-top washstand shelf with a small round basin, a brass tap and a folded towel on it",
  "left: a shaving brush standing on a small metal stand; right: a ceramic shaving bowl full of thick white lather",
  "left: a folding straight razor with a wooden handle, half open; right: a retro electric shaver in navy and cream",
  "left: an aftershave lotion bottle of amber glass with a round stopper; right: a rolled hot towel on a small wooden tray with wisps of steam"),
 'hand':(['hand_table','hand_files','hand_tube','hand_dropper','hand_bowl','hand_gloves','hand_polish'],
  "a small manicure table seen from the front, with a padded cream hand-rest cushion on top and a slim desk lamp bending over it",
  "left: a nail file and a nail buffer block laid side by side; right: a hand-cream tube with its cap off and a small swirl of cream",
  "left: a small amber glass dropper bottle of nail oil; right: a ceramic bowl of warm water with a few floating petals",
  "left: a pair of soft cream cotton gloves laid flat (empty gloves only); right: three small nail-polish bottles in dusty rose, navy and cream"),
 'soda':(['soda_fizz','soda_siphon','soda_bowl','soda_comb','soda_pump','soda_towel','soda_shower'],
  "a wide wavy band of sparkling fizzy water in slate blue and cream, with many round bubbles rising from it",
  "left: a vintage soda siphon bottle, glass with a metal head; right: a clear glass bowl of sparkling water full of bubbles",
  "left: a wooden wide-tooth comb; right: a foaming shampoo pump bottle with a mound of foam on top",
  "left: a rolled cream towel with a navy stripe standing in a small wicker ring; right: a handheld shower head with sparkling droplets"),
 'tools':(['tools_roll','tools_cup','tools_metal','tools_bonten','tools_tin','tools_box','tools_dish'],
  "a long fabric tool roll laid open flat, navy cloth with tan pockets, holding a row of different Japanese ear picks (bamboo and metal)",
  "left: three bamboo ear picks standing in a small ceramic cup; right: two slim metal ear picks, one with a spiral tip, crossed",
  "left: a single bamboo ear pick with a large fluffy white down puff on its end; right: a round tin of cotton swabs with its lid leaning beside it",
  "left: a small pale wooden box with a sliding lid, half open; right: a small ceramic dish with a neatly folded cotton cloth"),
 'wamizu':(['wamizu_stream','wamizu_shishi','wamizu_basin','wamizu_spout','wamizu_bamboo','wamizu_lantern','wamizu_bridge'],
  "a wide winding Japanese garden stream with rounded stepping stones crossing it, slate-blue water and tan banks",
  "left: a bamboo shishi-odoshi (deer scarer) tipping water onto stones; right: a stone water basin (tsukubai) with a bamboo ladle resting across it",
  "left: a bamboo water spout pouring a thin stream into a small stone pool; right: a cluster of tall bamboo stalks with leaves, painted in navy and slate blue",
  "left: a Japanese stone garden lantern with a warm light inside; right: a small arched wooden garden bridge"),
 'snack':(['snack_tray','snack_cookies','snack_choco','snack_apple','snack_soda','snack_popcorn','snack_fridge'],
  "a wide low wooden tray-table with a navy and cream checkered cloth draped over it",
  "left: a plate stacked with round cookies and crackers; right: a chocolate bar with its wrapper half peeled and one piece broken off",
  "left: a red apple with one bite taken out; right: a glass bottle of soda with a striped paper straw and tiny bubbles",
  "left: a bowl of popcorn; right: a small retro refrigerator with its door slightly open and warm light spilling out"),
 'calm':(['calm_wave','calm_lava','calm_scope','calm_fork','calm_bowl','calm_stones','calm_zafu'],
  "a wide ribbon of sound waves that starts jagged on the left and becomes a smooth gentle wave on the right, in layered cream, tan and slate-blue paper",
  "left: a lava lamp with slow round blobs and a warm glow; right: a small retro oscilloscope showing a smooth wave on its round screen",
  "left: a tuning fork standing on a wooden resonance box; right: a brass singing bowl on a small cushion with a wooden mallet",
  "left: a balanced stack of five smooth grey and cream stones; right: a round navy meditation cushion with cream piping"),
 'river':(['river_mount','river_spring','river_mill','river_bridge','river_boat','river_light','river_sail'],
  "a wide range of layered paper mountains in navy and slate blue, with a white waterfall falling down the middle into mist",
  "left: a small spring bubbling up between rounded grey rocks; right: a wooden water-mill hut with a turning water wheel",
  "left: a small stone arch bridge over a brook; right: a wooden rowboat with two oars floating on a small patch of calm water",
  "left: a white lighthouse on a rock with a warm light at the top; right: a small sailboat riding a curled sea wave"),
 'dream':(['dream_airship','dream_gondola','dream_sub','dream_rocket','dream_planet','dream_board','dream_scope'],
  "a wide retro airship (zeppelin) with a small gondola underneath, cream envelope with navy stripes",
  "left: a ropeway cable-car gondola hanging from a short piece of cable; right: a small round submarine with a periscope and a glowing porthole",
  "left: a retro rocket ship with fins, cream and navy with a round window; right: a ringed planet in tan and slate blue",
  "left: a small old-fashioned split-flap departure board on a pole with blank tiles (no letters); right: a brass telescope on a wooden tripod"),
 'dive':(['dive_surface','dive_muffs','dive_helmet','dive_conch','dive_jelly','dive_keys','dive_anchor'],
  "a wide band showing the surface of the sea from the side: gentle cream wave crests on top and deep slate-blue water below with a few bubbles",
  "left: a pair of big fluffy earmuffs, cream fur with a navy band; right: a vintage brass diving helmet with round windows",
  "left: a large spiral conch seashell; right: a soft translucent jellyfish in cream and dusty rose with trailing tentacles",
  "left: a computer keyboard half wrapped in a soft quilted blanket; right: an old iron anchor with a short length of chain"),
 # ── 12/25 23:34 に採用された2個（嵐がすぎるまで・ペットとうたたね）。pets だけは動物が主役なので、決まりの文を別にしている
 'storm':(['storm_cloud','storm_town','storm_tree','storm_vane','storm_puddle','storm_barrel','storm_moon'],
  "a wide bank of heavy storm clouds in layered navy and slate-blue paper, with one cream zig-zag lightning bolt coming down from the middle",
  "left: two narrow townhouses standing side by side, with warm glowing windows and wet shiny tiled roofs; right: a tree bending in the strong wind, its leaves painted in navy and slate blue, with a few leaves blowing off",
  "left: a brass weather vane with an arrow and compass arms on a short pole; right: a round rain puddle on a patch of cobblestone pavement, with ripple rings and a soft warm reflection",
  "left: a wooden rain barrel under a short bent downpipe, with water pouring in and a small splash; right: a small cream cloud drifting apart to show a crescent moon and two tiny stars"),
 'pets':(['pets_sofa','pets_cat','pets_dog','pets_hamster','pets_bowl','pets_yarn','pets_heart'],
  "a wide low sofa seen from the front, cream with a navy knitted blanket draped over one arm and two round cushions on it (nobody sitting on it)",
  "left: a cat curled up asleep in a round wicker basket bed, cream and tan fur; right: a dog asleep lying flat with its chin on its front paws, tan and cream fur with floppy ears",
  "left: a small wooden hamster hut beside an exercise wheel, with a tiny round cream-and-tan hamster sleeping in the doorway; right: a navy ceramic cat-food bowl full of kibble with a cream fish shape painted on its side and a few pieces of kibble beside it",
  "left: a ball of dusty-rose yarn with a loose thread and a small felt toy mouse; right: a heart-shaped cushion in dusty rose with a small paw print stitched on it",
  " Rules: no people, no hands, no human faces, no text or letters, no logos, no shadows on the background. The animals are asleep with simple gently closed eyes. Never use green, teal or yellow-green inside any object."),
}
def prompt(k,first=False):
    n,top,r1,r2,r3=S[k][:5];tail=S[k][5] if len(S[k])>5 else TAIL
    return (HEAD if first else NEXT)+f"TOP: {top}. ROW 1: {r1}. ROW 2: {r2}. ROW 3: {r3}."+tail
if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:
        f=k.endswith('!');k=k.rstrip('!');print(prompt(k,f));print()
