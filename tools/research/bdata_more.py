"""Builder data (packages, options, wheels, interiors, accessories, standard equipment) for the model years that had none yet.
From the makers' 2025-2027 order guides / brochures and period brochures for the older cars, written from research knowledge
(prices are MSRP-level estimates, marked conf:"estimate"). Writes src/bdata_more.js; paste it over the /*BDATA_MORE*/.../*BDATA_MORE_END*/ block in the template (right after var BDATA)."""
import json, os

def P(n, pr, tr, d, adds): return [n, pr, tr, d, adds]
def O(cat, n, pr, tr, d, adds, grp=None): return [cat, n, pr, tr, d, adds, grp]
def W(n, pr, tr=None): return [n, pr, tr]
def I(n, pr, tr=None): return [n, pr, tr]
def A(n, pr, d, key=None, adds=None): return [n, pr, d, key, adds or []]

SUV_AC = [A("All-Weather Floor Liners", 220, "Laser-fit rubber liners", "floorMats"), A("Cargo Area Tray", 140, "Molded cargo tray", "cargoTray"),
          A("Roof Rack Cross Bars", 400, "Aero cross bars for the roof rails", "crossbars"), A("Roof-Mounted Cargo Box", 900, "Lockable roof box", "roofBox"),
          A("Hitch-Mounted Bike Rack", 650, "2-bike platform rack", "bikeRackHitch"), A("Splash Guards", 160, "Front and rear mud guards", "mudflaps"),
          A("Cargo Net", 60, "Envelope cargo net", "cargoNet"), A("Wheel Locks", 80, "Locking lug nuts")]
CAR_AC = [A("All-Weather Floor Mats", 180, "Rubber floor mats", "floorMats"), A("Trunk Tray", 110, "Molded trunk tray", "cargoTray"),
          A("Rear Spoiler", 450, "Body-color decklid spoiler", "spoiler"), A("Black Badge Kit", 180, "Gloss-black emblems", "blackBadges"),
          A("Splash Guards", 150, "Front and rear splash guards", "mudflaps"), A("Wheel Locks", 80, "Locking lug nuts")]
SPORT_AC = [A("Car Cover (Indoor)", 450, "Fitted indoor car cover"), A("All-Weather Floor Mats", 200, "Rubber floor mats", "floorMats"),
            A("Paint Protection Film (Front)", 1900, "Clear film on the front end"), A("Black Badge Kit", 250, "Gloss-black emblems", "blackBadges"), A("Wheel Locks", 90, "Locking lug nuts")]
EV_AC = [A("Wall Charger (48 A)", 650, "Home Level 2 charger"), A("Mobile Charger", 300, "Portable 120/240 V charger"),
         A("All-Weather Floor Liners", 250, "Rubber liners", "floorMats"), A("Frunk Organizer", 90, "Front trunk bin"), A("Roof Cross Bars", 500, "Roof rack cross bars", "crossbars")]
OLD_AC = [A("Carpet Floor Mats", 120, "Dealer floor mats", "floorMats"), A("Splash Guards", 120, "Mud guards", "mudflaps"), A("Wheel Locks", 60, "Locking lug nuts")]
TRUCK_AC = SUV_AC + [A("Hitch Receiver", 350, "Class III receiver", "hitch", ["towPkg"])]

ADAS_NEW = ["acc", "bsm", "rcta", "autoHigh", "aeb", "lka"]

D = {}

# ---------------- Cadillac
ESC_STD = ADAS_NEW + ["pilot", "cam360", "rAeb", "heatedSeats", "ventSeats", "heatedWheel", "heatedRear", "remoteStart", "wirelessCharge", "powerLiftgate", "handsfreeLiftgate", "premiumAudio", "ambient", "thirdRow", "awd", "hud", "airSusp", "adaptiveDampers", "navigation", "digitalMirror"]
D["Cadillac Escalade ESV · 2026"] = {
  "pk": [P("Super Cruise (3-year plan included)", 0, None, "Hands-free driving on 750,000+ miles of compatible roads, automatic lane change", ["handsfree", "autoLC"]),
         P("Technology Package", 2500, ["esv_lux", "esv_sport"], "Night Vision, Enhanced Automatic Parking Assist, rear pedestrian alert", ["nightVision", "autopark"]),
         P("Executive Second Row Package", 9995, ["esv_platsport"], "Power-reclining second-row executive seats with massage, center console with cooled storage", ["massageSeats", "captains"]),
         P("Rear Seat Entertainment", 2500, None, "Dual 12.6-in. rear screens with HDMI and wireless headphones", ["rearEntertainment"])],
  "op": [O("exterior", "Sky Package (panoramic roof)", 1850, None, "Panoramic sunroof with power shade", ["panoRoof"]),
         O("mechanical", "Max Trailering Package", 850, ["esv_lux", "esv_sport", "esv_platsport"], "Enhanced cooling, 8,000-lb towing, integrated brake controller", ["towPkg"], "hitch"),
         O("interior", "AKG Studio Reference 36-speaker audio", 1200, ["esv_lux", "esv_sport"], "36 speakers with headrest speakers", ["premiumAudio"])],
  "wh": [W("22-in. Polished 12-spoke", 0, ["esv_lux"]), W("22-in. Gloss Black 6-split-spoke", 0, ["esv_sport", "esv_platsport"]), W("24-in. Polished 6-spoke", 2500, ["esv_lux", "esv_sport", "esv_platsport"]), W("22-in. V-Series forged", 0, ["esv_v"])],
  "int": [I("Jet Black semi-aniline leather", 0), I("Whisper Beige with Jet Black", 0, ["esv_lux", "esv_platsport"]), I("Sky Cool Gray", 0, ["esv_platsport"]), I("Jet Black with Adrenaline Red", 0, ["esv_v"])],
  "ac": SUV_AC + [A("Illuminated Running Boards", 1800, "Power-deploying lit running boards", None)],
  "std": {k: ESC_STD for k in ["esv_lux", "esv_sport", "esv_platsport", "esv_v"]},
  "nf": {"nightVision": ["Night Vision", "Infrared camera shows pedestrians and animals beyond the headlights."]}, "ty": None, "conf": "estimate", "src": "cadillac.com Escalade ESV 2026 order guide"}
D["Cadillac Escalade ESV · 2026"]["std"]["esv_v"] = ESC_STD + ["perfUpgrade", "sportExhaust", "perfBrakes"]
IQ_STD = ADAS_NEW + ["pilot", "handsfree", "autoLC", "cam360", "rAeb", "heatedSeats", "ventSeats", "heatedWheel", "heatedRear", "remoteStart", "wirelessCharge", "powerLiftgate", "handsfreeLiftgate", "premiumAudio", "ambient", "thirdRow", "awd", "panoRoof", "airSusp", "adaptiveDampers", "navigation", "hud", "autopark", "frontCam", "heatPump", "v2l"]
for G, pre in [("Cadillac Escalade IQ · 2026", "iq"), ("Cadillac Escalade IQL · 2026", "iql")]:
  D[G] = {"pk": [P("Executive Second Row Package", 9600, [pre + "_plux", pre + "_psport"], "Power-reclining executive seats with massage, 12.6-in. rear displays, center console", ["massageSeats", "captains", "rearEntertainment"]),
                 P("Power Bar & Pro Charging", 1450, None, "Onboard 10.2 kW power to the house, 19.2 kW AC charging", ["v2l", "fastAcCharge"]),
                 P("Night Vision", 1000, [pre + "_lux", pre + "_sport"], "Infrared camera view of pedestrians and animals", ["nightVision"])],
          "op": [O("mechanical", "Max Trailering Package", 600, None, "Trailer camera views, 8,000-lb towing, integrated brake controller", ["towPkg", "trailerAssist"], "hitch"),
                 O("interior", "Passenger 55-in. Pillar-to-Pillar display content", 0, [pre + "_plux", pre + "_psport"], "Passenger can watch video on the right half of the 55-in. screen", ["passengerDisplay"])],
          "wh": [W("24-in. Bright Machined", 0, [pre + "_lux", pre + "_plux"]), W("24-in. Gloss Black Sport", 0, [pre + "_sport", pre + "_psport"])],
          "int": [I("Jet Black / Sky Cool Gray", 0), I("Whisper Beige", 0, [pre + "_lux", pre + "_plux"]), I("Jet Black / Adrenaline Red", 0, [pre + "_sport", pre + "_psport"])],
          "ac": EV_AC + [A("Cargo Area Tray", 180, "Molded cargo tray", "cargoTray")],
          "std": {pre + s: IQ_STD for s in ["_lux", "_sport", "_plux", "_psport"]}, "nf": {"nightVision": ["Night Vision", "Infrared camera shows pedestrians and animals beyond the headlights."]}, "ty": None, "conf": "estimate", "src": "cadillac.com Escalade IQ 2026"}
XT5 = ADAS_NEW + ["rAeb", "heatedSeats", "remoteStart", "powerLiftgate", "wirelessCharge", "navigation"]
D["Cadillac XT5 · 2026"] = {
  "pk": [P("Driver Assist Package", 1300, ["xt5_plux", "xt5_sport"], "Adaptive cruise with stop & go, automatic seat belt tightening, enhanced automatic emergency braking", ["acc"]),
         P("Technology Package", 2500, ["xt5_plux", "xt5_sport"], "Surround Vision, head-up display, rear camera mirror, automatic parking assist", ["cam360", "hud", "digitalMirror", "autopark"]),
         P("Climate Package", 950, ["xt5_lux", "xt5_plux"], "Heated steering wheel, ventilated front seats, heated rear seats", ["heatedWheel", "ventSeats", "heatedRear"])],
  "op": [O("exterior", "UltraView panoramic sunroof", 1450, None, "Two-panel panoramic roof", ["panoRoof"]), O("mechanical", "Trailering Package", 650, ["xt5_plux", "xt5_sport"], "3,500-lb towing with hitch", ["towPkg"], "hitch")],
  "wh": [W("18-in. 6-spoke Ultra Bright", 0, ["xt5_lux"]), W("20-in. Polished", 0, ["xt5_plux"]), W("20-in. Gloss Black Sport", 0, ["xt5_sport"])],
  "int": [I("Jet Black leatherette", 0, ["xt5_lux"]), I("Jet Black leather", 0, ["xt5_plux", "xt5_sport"]), I("Sahara Beige leather", 0, ["xt5_plux"])],
  "ac": SUV_AC, "std": {"xt5_lux": XT5, "xt5_plux": XT5 + ["awd", "premiumAudio", "handsfreeLiftgate"], "xt5_sport": XT5 + ["awd", "adaptiveDampers", "premiumAudio"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "cadillac.com XT5 2026"}

# ---------------- Dodge
CH_STD = ["bsm", "rcta", "aeb", "lka", "autoHigh", "remoteStart", "wirelessCharge", "navigation"]
for G, pre, ev in [("Dodge Charger Sixpack · 2025", "dodge_charger_sp_", False), ("Dodge Charger Daytona · 2025", "dodge_charger_dt_", True)]:
  tr = [pre + s for s in ["rt2", "sp2", "rt4", "sp4"]]
  D[G] = {"pk": [P("Plus Group", 4995, None, "Heated/ventilated Nappa leather seats, heated wheel, 18-speaker Alpine audio, ambient lighting", ["heatedSeats", "ventSeats", "heatedWheel", "premiumAudio", "ambient"]),
                 P("Driver Convenience Group", 1495, None, "Adaptive cruise with stop & go, Active Driving Assist, surround view camera, digital rear mirror", ["acc", "pilot", "cam360", "digitalMirror"]),
                 P("Track Package", 3995, [pre + "sp2", pre + "sp4"], "Adaptive damping, Brembo 6-piston brakes, 20-in. wider wheels, launch control and line lock", ["adaptiveDampers", "perfBrakes", "launchCtrl"]),
                 P("Blacktop Package", 1595, None, "Gloss-black wheels, badges and exterior accents", ["blacktop"])],
          "op": [O("exterior", "Panoramic glass roof (Glass Sky)", 1695, None, "Fixed full-length glass roof", ["panoRoof"]), O("exterior", "Hood and deck stripes", 995, None, "Dual Carbon stripes", [], "stripes")],
          "wh": [W("20-in. Satin Carbon", 0, [pre + "rt2", pre + "rt4"]), W("20-in. Black Noise", 0, [pre + "sp2", pre + "sp4"]), W("20-in. Warp Speed forged", 1995, [pre + "sp2", pre + "sp4"])],
          "int": [I("Black cloth", 0, [pre + "rt2", pre + "rt4"]), I("Black Nappa leather", 0, [pre + "sp2", pre + "sp4"]), I("Black / Demonic Red Nappa", 595)],
          "ac": CAR_AC + ([A("Wall Charger (48 A)", 650, "Home Level 2 charger")] if ev else []),
          "std": {k: CH_STD + (["heatPump"] if ev else []) for k in tr}, "nf": {}, "ty": None, "conf": "estimate", "src": "dodge.com Charger 2025 order guide"}
D["Dodge Hornet · 2025"] = {
  "pk": [P("Tech Pack", 1995, ["dodge_hornet_gt", "dodge_hornet_rt"], "Adaptive cruise with stop & go, Active Driving Assist, parking sensors, hands-free liftgate", ["acc", "pilot", "handsfreeLiftgate"]),
         P("Track Pack", 1995, ["dodge_hornet_gtp", "dodge_hornet_rt"], "Dual-mode adaptive dampers, 20-in. wheels, Brembo 4-piston brakes", ["adaptiveDampers", "perfBrakes"]),
         P("Blacktop Package", 695, None, "Gloss-black wheels, badges and mirrors", ["blacktop"]), P("Plus Package", 5195, ["dodge_hornet_gt", "dodge_hornet_rt"], "Leather heated/ventilated seats, Harman Kardon audio, wireless charging", ["heatedSeats", "ventSeats", "premiumAudio", "wirelessCharge"])],
  "op": [O("exterior", "Dual-pane sunroof", 1495, None, "Power sunroof", ["sunroof"])],
  "wh": [W("18-in. Black Noise", 0, ["dodge_hornet_gt"]), W("20-in. Black Noise", 0, ["dodge_hornet_gtp", "dodge_hornet_rt"])],
  "int": [I("Black cloth", 0, ["dodge_hornet_gt"]), I("Black / Red leather", 0, ["dodge_hornet_gtp", "dodge_hornet_rt"])], "ac": SUV_AC,
  "std": {"dodge_hornet_gt": ["aeb", "lka", "bsm", "rcta", "autoHigh", "awd", "remoteStart"], "dodge_hornet_gtp": ["aeb", "lka", "bsm", "rcta", "autoHigh", "acc", "pilot", "awd", "heatedSeats", "wirelessCharge", "premiumAudio", "remoteStart"],
          "dodge_hornet_rt": ["aeb", "lka", "bsm", "rcta", "autoHigh", "awd", "remoteStart", "phev"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "dodge.com Hornet 2025"}

# ---------------- Lucid
LA = ["acc", "pilot", "autoLC", "bsm", "rcta", "aeb", "lka", "autoHigh", "cam360", "rAeb", "autopark", "heatedSeats", "heatedWheel", "panoRoof", "wirelessCharge", "premiumAudio", "ambient", "navigation", "heatPump", "digitalKey"]
D["Lucid Air · 2026"] = {
  "pk": [P("DreamDrive Pro", 2500, ["lucid_air_tour"], "Highway Assist with hands-free driving, lidar, automatic lane change, rear-seat hands-free", ["handsfree", "autoLC"]),
         P("Comfort+ Package", 2400, ["lucid_air_pure", "lucid_air_tour"], "Ventilated and massaging front seats, heated rear seats", ["ventSeats", "massageSeats", "heatedRear"]),
         P("Surreal Sound Pro", 1500, ["lucid_air_pure", "lucid_air_tour"], "21-speaker Dolby Atmos audio", ["premiumAudio"]), P("Stealth Appearance", 1000, None, "Black exterior trim and badges", ["blackLook"])],
  "op": [O("mechanical", "Sapphire track brakes (carbon ceramic)", 15000, ["lucid_air_saph"], "Carbon-ceramic brakes", ["perfBrakes"])],
  "wh": [W("19-in. Range", 0, ["lucid_air_pure", "lucid_air_tour"]), W("20-in. Aero Blade", 1500, ["lucid_air_tour"]), W("21-in. Aero Dream", 0, ["lucid_air_gt"]), W("20/21-in. Sapphire forged", 0, ["lucid_air_saph"])],
  "int": [I("Mojave PurLuxe", 0), I("Santa Monica Nappa", 3000, ["lucid_air_tour", "lucid_air_gt"]), I("Tahoe", 0, ["lucid_air_gt"]), I("Sapphire Alcantara", 0, ["lucid_air_saph"])], "ac": EV_AC,
  "std": {"lucid_air_pure": LA, "lucid_air_tour": LA, "lucid_air_gt": LA + ["handsfree", "ventSeats", "massageSeats", "heatedRear"], "lucid_air_saph": LA + ["handsfree", "ventSeats", "perfUpgrade", "launchCtrl"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "lucidmotors.com Air 2026"}
D["Lucid Gravity · 2026"] = {
  "pk": [P("Comfort+ Package", 2900, ["lucid_grav_tour"], "Massage and ventilated front seats, heated second row", ["massageSeats", "ventSeats", "heatedRear"]),
         P("Towing Package", 1200, None, "6,000-lb towing with hitch and trailer assist", ["towPkg", "trailerAssist"]), P("Third Row Seating", 0, None, "7-seat layout", ["thirdRow"])],
  "op": [O("interior", "Second-row captain's chairs", 1000, None, "6-seat layout", ["captains"])], "wh": [W("20-in. Range", 0, ["lucid_grav_tour"]), W("22-in. Aero Blade", 0, ["lucid_grav_gt"])],
  "int": [I("Mojave", 0), I("Tahoe", 0, ["lucid_grav_gt"])], "ac": EV_AC + [A("Cargo Tray", 180, "Cargo area tray", "cargoTray")],
  "std": {"lucid_grav_tour": LA + ["awd", "powerLiftgate"], "lucid_grav_gt": LA + ["awd", "powerLiftgate", "handsfree", "airSusp", "ventSeats"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "lucidmotors.com Gravity 2026"}

# ---------------- older cars (period equipment: no driver aids beyond what's listed)
D["Acura MDX · 2010"] = {
  "pk": [P("Technology Package", 4430, ["mdx10_base"], "Acura Navigation with real-time traffic, rearview camera, ELS 10-speaker surround audio, solar-sensing climate", ["navigation", "premiumAudio"]),
         P("Advance Package", 3500, ["mdx10_tech"], "Adaptive Cruise Control, Collision Mitigation Braking, Active Damper System, ventilated seats, Blind Spot Information", ["acc", "adaptiveDampers", "ventSeats", "bsm"]),
         P("Entertainment Package", 1300, ["mdx10_tech"], "Rear DVD entertainment with 9-in. screen, heated second-row seats", ["rearEntertainment", "heatedRear"])],
  "op": [O("mechanical", "Tow hitch", 450, None, "5,000-lb towing", ["towPkg"], "hitch")], "wh": [W("18-in. Alloy", 0, ["mdx10_base", "mdx10_tech", "mdx10_ent"]), W("19-in. Alloy", 0, ["mdx10_adv"])],
  "int": [I("Ebony leather", 0), I("Parchment leather", 0), I("Taupe leather", 0)], "ac": OLD_AC + [A("Roof Rack Cross Bars", 300, "Cross bars", "crossbars")],
  "std": {"mdx10_base": ["heatedSeats", "sunroof", "awd", "thirdRow"], "mdx10_tech": ["heatedSeats", "sunroof", "awd", "thirdRow", "navigation", "premiumAudio"], "mdx10_adv": ["heatedSeats", "sunroof", "awd", "thirdRow", "navigation", "premiumAudio", "acc", "bsm", "ventSeats", "adaptiveDampers"], "mdx10_ent": ["heatedSeats", "sunroof", "awd", "thirdRow", "navigation", "premiumAudio", "rearEntertainment", "heatedRear"]},
  "nf": {}, "ty": None, "conf": "estimate", "src": "2010 Acura MDX brochure"}
F17 = ["remoteStart"]
D["Ford Fusion · 2017"] = {
  "pk": [P("Driver Assist Package", 1195, ["fus17_se", "fus17_ti", "fus17_hyb", "fus17_energi"], "BLIS with cross-traffic alert, Lane-Keeping System, auto high beams, heated mirrors", ["bsm", "rcta", "lka", "autoHigh"]),
         P("Adaptive Cruise & Collision Warning", 1000, ["fus17_ti", "fus17_sport", "fus17_plat", "fus17_hyb", "fus17_energi"], "Adaptive Cruise Control and Pre-Collision Assist with pedestrian detection", ["acc", "aeb"]),
         P("Technology Package", 1185, ["fus17_se"], "SYNC 3 with 8-in. touchscreen, dual-zone climate, remote start", ["remoteStart"]),
         P("Enhanced Active Park Assist", 895, ["fus17_ti", "fus17_sport", "fus17_plat"], "Parallel and perpendicular park assist, front/rear parking sensors", ["autopark"])],
  "op": [O("exterior", "Power moonroof", 1195, ["fus17_se", "fus17_ti", "fus17_hyb", "fus17_sport"], "Power tilt/slide moonroof", ["sunroof"]), O("interior", "Voice-activated Navigation", 795, ["fus17_se", "fus17_ti", "fus17_hyb", "fus17_energi"], "SYNC 3 navigation", ["navigation"])],
  "wh": [W("16-in. Steel with covers", 0, ["fus17_s"]), W("17-in. Alloy", 0, ["fus17_se", "fus17_hyb", "fus17_energi"]), W("18-in. Alloy", 0, ["fus17_ti"]), W("19-in. Ebony Black", 0, ["fus17_sport", "fus17_plat"])],
  "int": [I("Ebony cloth", 0, ["fus17_s", "fus17_se", "fus17_hyb"]), I("Ebony leather", 0, ["fus17_ti", "fus17_sport", "fus17_energi"]), I("Cognac Bridge of Weir leather", 0, ["fus17_plat"])], "ac": CAR_AC,
  "std": {"fus17_s": F17[:0] + ["aeb"][:0], "fus17_se": ["remoteStart"], "fus17_ti": ["remoteStart", "heatedSeats", "navigation", "premiumAudio", "bsm", "rcta"], "fus17_sport": ["remoteStart", "heatedSeats", "navigation", "premiumAudio", "bsm", "rcta", "awd", "adaptiveDampers"],
          "fus17_plat": ["remoteStart", "heatedSeats", "ventSeats", "heatedWheel", "navigation", "premiumAudio", "bsm", "rcta", "acc", "lka", "autoHigh", "sunroof", "awd"], "fus17_hyb": ["remoteStart"], "fus17_energi": ["remoteStart", "heatedSeats", "navigation"]},
  "nf": {}, "ty": None, "conf": "estimate", "src": "2017 Ford Fusion order guide"}
D["Ford Mustang · 2007"] = {
  "pk": [P("Pony Package", 595, ["must07_v6", "must07_v6p"], "17-in. wheels, upgraded suspension, fog lamps, rear spoiler", ["sportSusp"]), P("Interior Upgrade Package", 495, ["must07_v6p", "must07_gtp"], "Color-configurable instrument lighting, aluminum trim", ["ambient"]),
         P("Shaker 1000 Audio", 1295, ["must07_v6p", "must07_gtp"], "1,000-watt Shaker audio with 10-in. subwoofers", ["premiumAudio"]), P("GT/CS California Special", 1895, ["must07_gtp"], "18-in. wheels, unique fascias, side scoops, stripes", [])],
  "op": [O("mechanical", "5-speed automatic", 995, ["must07_v6", "must07_v6p", "must07_gt", "must07_gtp"], "5R55S automatic", []), O("interior", "Heated leather seats", 495, ["must07_v6p", "must07_gtp"], "Heated front seats", ["heatedSeats"]),
         O("interior", "DVD Navigation", 1995, ["must07_gtp", "must07_gt500"], "DVD-based navigation", ["navigation"]), O("exterior", "Le Mans stripes", 595, None, "Over-the-top racing stripes", [], "stripes")],
  "wh": [W("16-in. Painted", 0, ["must07_v6", "must07_v6p"]), W("17-in. Bright Machined", 0, ["must07_gt", "must07_gtp"]), W("18-in. Shelby", 0, ["must07_gt500"])],
  "int": [I("Dark Charcoal cloth", 0, ["must07_v6", "must07_gt"]), I("Dark Charcoal leather", 0, ["must07_v6p", "must07_gtp", "must07_gt500"]), I("Red leather", 0, ["must07_v6p", "must07_gtp"])], "ac": OLD_AC + [A("Rear Spoiler", 350, "Pedestal spoiler", "spoiler")],
  "std": {"must07_v6": ["a"][:0], "must07_v6p": ["premiumAudio"], "must07_gt": ["lsd"], "must07_gtp": ["lsd", "premiumAudio"], "must07_gt500": ["lsd", "premiumAudio", "perfBrakes", "perfUpgrade"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "2007 Ford Mustang brochure"}
D["Kia Sportage · 2007"] = {
  "pk": [P("Premium Package", 1500, ["sport07_ex"], "Leather seats, heated front seats, power sunroof", ["heatedSeats", "sunroof"]), P("Appearance Package", 600, ["sport07_lx", "sport07_lxv6"], "Alloy wheels, roof rails, fog lights", [])],
  "op": [O("mechanical", "Tow hitch", 350, None, "2,000-lb towing", ["towPkg"], "hitch")], "wh": [W("16-in. Steel", 0, ["sport07_lx"]), W("16-in. Alloy", 0, ["sport07_lxv6", "sport07_ex"])],
  "int": [I("Black cloth", 0), I("Beige leather", 0, ["sport07_ex"])], "ac": OLD_AC + [A("Roof Cross Bars", 250, "Cross bars", "crossbars")],
  "std": {"sport07_lx": [], "sport07_lxv6": ["awd"], "sport07_ex": ["awd"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "2007 Kia Sportage brochure"}

# ---------------- Rivian
RV = ["acc", "pilot", "autoLC", "bsm", "rcta", "aeb", "lka", "autoHigh", "cam360", "rAeb", "heatedSeats", "ventSeats", "heatedWheel", "heatedRear", "panoRoof", "wirelessCharge", "premiumAudio", "ambient", "navigation", "awd", "airSusp", "handsfree", "frontCam", "dashcam"]
for G, pre, truck in [("Rivian R1T · 2027", "r1t", True), ("Rivian R1S · 2027", "r1s", False)]:
  tr = [pre + "_prem", pre + "_perf", pre + "_quad"]
  D[G] = {"pk": [P("Autonomy+", 2500, None, "Universal Hands-Free on 3.5 million miles of roads, automatic lane change", ["handsfree", "autoLC"]),
                 P("Max Pack battery", 4000, [pre + "_prem", pre + "_perf"], "Longer-range battery pack", ["extRange"]), P("Camp Mode & Gear", 1800, None, "Air compressor, camp lighting, gear tunnel accessories" if truck else "Air compressor, camp lighting", ["airCompressor"])],
          "op": [O("mechanical", "Off-road upgrade (AT tires, 34-in.)", 1500, None, "20-in. all-terrain wheels and tires", ["offroad"]), O("exterior", "Powered tonneau cover" if truck else "Third row seating", 3000 if truck else 0, None, "Powered tonneau" if truck else "7 seats", ["powerTonneau"] if truck else ["thirdRow"])],
          "wh": [W("21-in. Road", 0), W("20-in. All-Terrain Dark", 0), W("22-in. Sport Bright", 2500, [pre + "_perf", pre + "_quad"])],
          "int": [I("Black Mountain vegan leather", 0), I("Ocean Coast", 2000), I("Sand Dunes", 0, [pre + "_quad"])], "ac": EV_AC + ([A("Hitch Receiver", 0, "Class IV receiver", "hitch", ["towPkg"])] if truck else []),
          "std": {k: RV for k in tr}, "nf": {}, "ty": None, "conf": "estimate", "src": "rivian.com configurator 2027"}
D["Rivian R2 · 2027"] = {"pk": [P("Autonomy+", 2500, None, "Universal Hands-Free and automatic lane change", ["handsfree", "autoLC"]), P("Camp kit", 900, None, "Rear camp lighting and air compressor", ["airCompressor"])],
  "op": [O("mechanical", "All-terrain tires", 1200, None, "AT tires on 20-in. wheels", ["offroad"])], "wh": [W("20-in. Road", 0), W("21-in. Sport", 1500, ["r2_prem", "r2_perf"])], "int": [I("Black Mountain", 0), I("Ocean Coast", 1000)], "ac": EV_AC,
  "std": {"r2_std": [f for f in RV if f not in ("airSusp", "handsfree", "ventSeats")], "r2_prem": [f for f in RV if f not in ("airSusp", "handsfree")], "r2_perf": [f for f in RV if f != "airSusp"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "rivian.com R2"}

# ---------------- Jeep
JL = ADAS_NEW + ["rAeb", "remoteStart", "powerLiftgate", "thirdRow", "wirelessCharge", "navigation"]
D["Jeep Grand Cherokee L · 2026"] = {
  "pk": [P("Luxury Tech Group", 1995, ["gcl_laredo", "gcl_limited"], "Heated/ventilated seats, heated wheel, hands-free liftgate, power-fold mirrors", ["ventSeats", "heatedWheel", "handsfreeLiftgate"]),
         P("Advanced ProTech Group", 2995, ["gcl_limited", "gcl_reserve"], "Active Driving Assist, surround view, night vision, head-up display, parking assist", ["pilot", "cam360", "nightVision", "hud", "autopark"]),
         P("Off-Road Group", 1095, ["gcl_limited", "gcl_reserve"], "Quadra-Drive II with rear e-LSD, skid plates, tow hooks", ["offroad", "skidPlate", "eLsd"]),
         P("McIntosh Entertainment Group", 2995, ["gcl_reserve"], "19-speaker McIntosh audio", ["premiumAudio"])],
  "op": [O("exterior", "Dual-pane panoramic sunroof", 1795, None, "CommandView panoramic roof", ["panoRoof"]), O("mechanical", "Trailer Tow Group IV", 995, None, "6,200-lb towing, Class IV hitch", ["towPkg"], "hitch"), O("mechanical", "Quadra-Lift air suspension", 1995, ["gcl_limited", "gcl_reserve"], "Height-adjustable air suspension", ["airSusp"])],
  "wh": [W("18-in. Silver", 0, ["gcl_laredo"]), W("20-in. Polished", 0, ["gcl_limited"]), W("21-in. Polished", 0, ["gcl_reserve", "gcl_summit"])],
  "int": [I("Global Black cloth", 0, ["gcl_laredo"]), I("Global Black leather", 0, ["gcl_limited", "gcl_reserve"]), I("Tupelo Palermo leather", 0, ["gcl_reserve", "gcl_summit"])], "ac": TRUCK_AC,
  "std": {"gcl_laredo": JL, "gcl_limited": JL + ["heatedSeats", "heatedWheel", "awd"], "gcl_reserve": JL + ["heatedSeats", "ventSeats", "heatedWheel", "awd", "pilot", "panoRoof", "premiumAudio"], "gcl_summit": JL + ["heatedSeats", "ventSeats", "massageSeats", "heatedWheel", "awd", "pilot", "cam360", "hud", "panoRoof", "premiumAudio", "airSusp", "nightVision", "autopark"]},
  "nf": {"nightVision": ["Night Vision", "Infrared view of pedestrians and animals ahead."]}, "ty": None, "conf": "estimate", "src": "jeep.com Grand Cherokee L 2026"}
GW = ADAS_NEW + ["pilot", "cam360", "rAeb", "heatedSeats", "ventSeats", "heatedWheel", "heatedRear", "remoteStart", "powerLiftgate", "handsfreeLiftgate", "thirdRow", "awd", "airSusp", "premiumAudio", "navigation", "wirelessCharge"]
D["Jeep Grand Wagoneer L · 2026"] = {
  "pk": [P("Hands-Free Active Driving Assist", 1995, None, "Hands-free driving on 100,000+ miles of mapped roads", ["handsfree"]), P("Rear Seat Entertainment Group", 2495, None, "Dual 10.1-in. rear screens with Amazon Fire TV", ["rearEntertainment"]),
         P("Passenger Display", 995, ["gwl_base", "gwl_limited"], "10.25-in. front passenger screen", ["passengerDisplay"])],
  "op": [O("exterior", "Dual-pane panoramic sunroof", 1495, ["gwl_base"], "Panoramic roof", ["panoRoof"]), O("mechanical", "Advanced Tow Package", 895, None, "10,000-lb towing, Class IV hitch", ["towPkg"], "hitch")],
  "wh": [W("20-in. Polished", 0, ["gwl_base"]), W("22-in. Polished", 0, ["gwl_limited", "gwl_summit"])], "int": [I("Global Black Palermo leather", 0), I("Sea Salt Palermo", 0), I("Tupelo Palermo", 0, ["gwl_summit"])], "ac": TRUCK_AC,
  "std": {"gwl_base": GW, "gwl_limited": GW + ["panoRoof", "massageSeats"], "gwl_summit": GW + ["panoRoof", "massageSeats", "hud", "nightVision", "passengerDisplay"]}, "nf": {"nightVision": ["Night Vision", "Infrared view of pedestrians and animals ahead."]}, "ty": None, "conf": "estimate", "src": "jeep.com Grand Wagoneer L 2026"}

# ---------------- Hyundai / Kia / BMW / Toyota / Lexus / Volvo older
PAL = ["aeb", "lka", "bsm", "rcta", "acc", "autoHigh", "pilot", "remoteStart", "thirdRow"]
D["Hyundai Palisade · 2022"] = {"pk": [P("Premium Package", 2250, ["pal22_sel"], "Leather seats, power liftgate, Harman Kardon audio, sunroof", ["powerLiftgate", "premiumAudio", "sunroof"]), P("Convenience Package", 2050, ["pal22_sel"], "Highway Driving Assist, 12.3-in. digital cluster, Smart Power Liftgate", ["handsfree"])],
  "op": [O("interior", "Second-row captain's chairs", 0, ["pal22_sel", "pal22_lim"], "7-seat layout", ["captains"]), O("mechanical", "HTRAC AWD", 1700, ["pal22_se", "pal22_sel"], "Hyundai HTRAC all-wheel drive", ["awd"]), O("mechanical", "Tow hitch", 450, None, "5,000-lb towing", ["towPkg"], "hitch")],
  "wh": [W("18-in. Alloy", 0, ["pal22_se", "pal22_sel"]), W("20-in. Alloy", 0, ["pal22_lim", "pal22_cal"])], "int": [I("Black cloth", 0, ["pal22_se"]), I("Black leather", 0, ["pal22_sel", "pal22_lim"]), I("Beige Nappa", 0, ["pal22_cal"])], "ac": SUV_AC,
  "std": {"pal22_se": PAL, "pal22_sel": PAL + ["heatedSeats"], "pal22_lim": PAL + ["heatedSeats", "ventSeats", "heatedWheel", "heatedRear", "cam360", "hud", "sunroof", "premiumAudio", "awd", "powerLiftgate", "navigation", "rAeb"], "pal22_cal": PAL + ["heatedSeats", "ventSeats", "heatedWheel", "heatedRear", "cam360", "hud", "sunroof", "premiumAudio", "awd", "powerLiftgate", "navigation", "rAeb", "digitalMirror"]},
  "nf": {}, "ty": None, "conf": "estimate", "src": "2022 Hyundai Palisade order guide"}
K5 = ["aeb", "lka", "bsm", "rcta", "autoHigh", "acc", "pilot", "remoteStart", "wirelessCharge"]
D["Kia K5 · 2026"] = {"pk": [P("Premium Package", 1800, ["k5_gtl", "k5_gtl_awd"], "Panoramic sunroof, heated/ventilated seats, Bose audio, heated wheel", ["panoRoof", "ventSeats", "heatedSeats", "premiumAudio", "heatedWheel"]),
  P("Tech Package", 1200, ["k5_gtl", "k5_ex"], "Highway Driving Assist, surround view, parking assist, digital key", ["handsfree", "cam360", "digitalKey"])], "op": [O("exterior", "Sunroof", 1000, ["k5_lxs", "k5_ex"], "Power sunroof", ["sunroof"])],
  "wh": [W("16-in. Alloy", 0, ["k5_lxs"]), W("18-in. Alloy", 0, ["k5_gtl", "k5_gtl_awd", "k5_ex"]), W("19-in. GT", 0, ["k5_gt"])], "int": [I("Black cloth", 0, ["k5_lxs"]), I("Black SynTex", 0, ["k5_gtl", "k5_gtl_awd", "k5_ex"]), I("Red SynTex", 0, ["k5_gt", "k5_gtl"])], "ac": CAR_AC,
  "std": {"k5_lxs": K5, "k5_gtl": K5 + ["heatedSeats"], "k5_gtl_awd": K5 + ["heatedSeats", "awd"], "k5_gt": K5 + ["heatedSeats", "ventSeats", "premiumAudio", "sportSusp"], "k5_ex": K5 + ["heatedSeats", "heatedWheel"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "kia.com K5 2026"}
X5 = ["aeb", "lka", "bsm", "rcta", "autoHigh", "heatedSeats", "panoRoof", "powerLiftgate", "navigation", "awd", "remoteStart", "wirelessCharge"]
D["BMW X5 · 2019"] = {"pk": [P("Driving Assistance Professional", 1700, None, "Active Driving Assistant Pro with Extended Traffic Jam Assistant, lane change assistant, evasion aid", ["acc", "pilot", "autoLC"]),
  P("Premium Package", 2950, None, "Head-up display, gesture control, ambient lighting, wireless charging, heated wheel", ["hud", "ambient", "heatedWheel"]), P("Parking Assistance Package", 700, None, "Surround View with 3D, Parking Assistant Plus, Back-up Assistant", ["cam360", "autopark"]),
  P("Dynamic Handling Package", 3500, None, "Adaptive M suspension Professional, Integral Active Steering, M Sport brakes", ["adaptiveDampers", "airSusp", "perfBrakes"]), P("Luxury Seating Package", 1650, None, "Front ventilated and massage seats", ["ventSeats", "massageSeats"])],
  "op": [O("interior", "Harman Kardon surround sound", 875, None, "16-speaker audio", ["premiumAudio"]), O("interior", "Bowers & Wilkins Diamond", 3400, ["bmw19_50i"], "20-speaker B&W audio", ["premiumAudio"]), O("mechanical", "Trailer hitch", 550, None, "Class III receiver", ["towPkg"], "hitch"), O("interior", "Third row seat", 1700, None, "7-seat layout", ["thirdRow"])],
  "wh": [W("19-in. V-spoke", 0), W("20-in. Y-spoke", 1300), W("21-in. M Y-spoke", 2050)], "int": [I("Black Vernasca leather", 0), I("Cognac Vernasca", 0), I("Ivory White Merino", 3150, ["bmw19_50i"])], "ac": SUV_AC,
  "std": {"bmw19_40i": X5, "bmw19_50i": X5 + ["acc", "premiumAudio"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "2019 BMW X5 order guide"}
TSSP = ["aeb", "lka", "acc", "autoHigh"]
D["Toyota RAV4 · 2018"] = {"pk": [P("Advanced Technology Package", 1100, None, "Bird's Eye View camera, Smart Key, JBL audio upgrade", ["cam360", "premiumAudio"])], "op": [O("mechanical", "Tow hitch", 299, None, "1,500-lb towing", ["towPkg"], "hitch")],
  "wh": [W("18-in. Alloy", 0)], "int": [I("Black SofTex", 0), I("Ash SofTex", 0)], "ac": SUV_AC,
  "std": {"rav4_18_lim": TSSP + ["bsm", "rcta", "heatedSeats", "sunroof", "powerLiftgate", "navigation", "awd"], "rav4_18_hlim": TSSP + ["bsm", "rcta", "heatedSeats", "sunroof", "powerLiftgate", "navigation", "awd"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "2018 Toyota RAV4 order guide"}
TSS2 = ["aeb", "lka", "acc", "pilot", "autoHigh"]
D["Toyota Camry · 2022"] = {"pk": [P("Driver Assist Package", 1150, None, "Bird's Eye View camera, head-up display, auto-dimming mirror, rear cross-traffic braking", ["cam360", "hud", "rAeb"]), P("JBL Audio with Navigation", 1100, None, "9-speaker JBL with navigation", ["premiumAudio", "navigation"])],
  "op": [O("exterior", "Panoramic glass roof", 1050, None, "Fixed panoramic roof with power front moonroof", ["panoRoof"])], "wh": [W("18-in. Alloy", 0)], "int": [I("Black leather", 0), I("Macadamia leather", 0)], "ac": CAR_AC,
  "std": {"camry22_xle": TSS2 + ["bsm", "rcta", "heatedSeats", "sunroof", "wirelessCharge"], "camry22_xlev6": TSS2 + ["bsm", "rcta", "heatedSeats", "sunroof", "wirelessCharge"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "2022 Toyota Camry order guide"}
def toy(G, trims, std, pk=None, op=None, ac=SUV_AC, wh=None, intr=None, src=""):
  D[G] = {"pk": pk or [], "op": op or [], "wh": wh or [W("Standard alloy", 0)], "int": intr or [I("Black", 0)], "ac": ac, "std": {k: std[i] if isinstance(std, list) and std and isinstance(std[0], list) else std for i, k in enumerate(trims)}, "nf": {}, "ty": None, "conf": "estimate", "src": src}
toy("Toyota 4Runner · 2022", ["toy_4runner22_trd", "toy_4runner22_lim"], [TSSP + ["offroad", "awd", "rAeb"], TSSP + ["awd", "heatedSeats", "ventSeats", "sunroof", "premiumAudio", "navigation", "cam360", "bsm", "rcta"]],
    pk=[P("TRD Off-Road Premium", 1500, ["toy_4runner22_trd"], "Leather, heated/ventilated seats, sunroof", ["heatedSeats", "ventSeats", "sunroof"]), P("KDSS suspension", 1750, ["toy_4runner22_trd"], "Kinetic Dynamic Suspension System", ["kdss"])],
    op=[O("exterior", "Power sunroof", 850, ["toy_4runner22_trd"], "Power tilt/slide sunroof", ["sunroof"]), O("interior", "Third row seat", 1365, ["toy_4runner22_lim"], "7-seat layout", ["thirdRow"])], ac=TRUCK_AC, src="2022 Toyota 4Runner order guide")
toy("Toyota C-HR · 2021", ["toy_chr21_lim"], TSS2 + ["bsm", "rcta", "heatedSeats"], ac=SUV_AC, src="2021 Toyota C-HR")
toy("Toyota Corolla iM · 2018", ["toy_corolla_im18"], TSSP[:2] + ["autoHigh"], op=[O("interior", "Navigation", 600, None, "Entune navigation", ["navigation"])], ac=CAR_AC, src="2018 Corolla iM")
toy("Toyota Highlander · 2019", ["toy_highlander19_lim", "toy_highlander19_hlim"], TSSP + ["bsm", "rcta", "heatedSeats", "ventSeats", "panoRoof", "premiumAudio", "navigation", "powerLiftgate", "thirdRow", "awd"],
    pk=[P("Driver Technology Package", 1435, None, "Bird's Eye View camera, auto-dimming mirrors, rain-sensing wipers", ["cam360"])], op=[O("interior", "Rear Seat Entertainment", 1810, None, "Blu-ray rear entertainment", ["rearEntertainment"])], src="2019 Highlander")
toy("Toyota Land Cruiser · 2021", ["toy_lc200"], TSS2[:1] + ["lka", "acc", "autoHigh", "bsm", "rcta", "cam360", "heatedSeats", "ventSeats", "heatedWheel", "sunroof", "premiumAudio", "navigation", "awd", "offroad"], ac=TRUCK_AC, src="2021 Land Cruiser Heritage")
toy("Toyota Prius · 2020", ["toy_prius20_le", "toy_prius20_awde"], TSSP + ["bsm", "rcta"], pk=[P("Advanced Technology Package", 1000, ["toy_prius20_awde"], "Head-up display, moonroof", ["hud", "sunroof"])], ac=CAR_AC, src="2020 Prius")
toy("Toyota Sequoia · 2021", ["toy_sequoia21_lim"], TSSP + ["bsm", "rcta", "heatedSeats", "sunroof", "powerLiftgate", "thirdRow", "awd", "navigation", "premiumAudio"],
    op=[O("interior", "Rear Seat Entertainment", 1920, None, "Blu-ray rear entertainment", ["rearEntertainment"]), O("interior", "Second-row captain's chairs", 300, None, "7-seat layout", ["captains"])], ac=TRUCK_AC, src="2021 Sequoia")
toy("Toyota Sienna · 2019", ["toy_sienna19_xle"], TSSP + ["bsm", "rcta", "heatedSeats", "sunroof", "powerLiftgate", "thirdRow"], op=[O("interior", "Rear Seat Entertainment", 1995, None, "16.4-in. dual-view screen", ["rearEntertainment"])], src="2019 Sienna")
toy("Toyota Tacoma · 2022", ["toy_tacoma22_trd"], TSSP + ["awd"], pk=[P("Premium Package", 2200, None, "Blind Spot Monitor, sunroof, JBL audio, navigation, wireless charging", ["bsm", "rcta", "sunroof", "premiumAudio", "navigation"]), P("Tow Package", 650, None, "6,800-lb towing", ["towPkg"])], ac=TRUCK_AC, src="2022 Tacoma")
toy("Toyota Tundra · 2020", ["toy_tundra20_sr5"], TSSP + ["awd"], pk=[P("SR5 Upgrade Package", 1100, None, "Blind Spot Monitor with RCTA, power seat", ["bsm", "rcta"]), P("TRD Off-Road Package", 3800, None, "Bilstein shocks, skid plates, 18-in. wheels", ["offroad", "skidPlate"])], ac=TRUCK_AC, src="2020 Tundra")
toy("Lexus GX · 2022", ["lex_gx460"], TSSP + ["bsm", "rcta", "heatedSeats", "ventSeats", "sunroof", "navigation", "thirdRow", "awd", "airSusp"], pk=[P("Luxury Package", 7200, None, "Semi-aniline leather, adaptive variable suspension, heated wheel", ["adaptiveDampers", "heatedWheel"]), P("Mark Levinson audio", 1500, None, "17-speaker Mark Levinson", ["premiumAudio"])], ac=TRUCK_AC, src="2022 GX 460")
toy("Lexus LX · 2020", ["lex_lx570"], TSSP + ["bsm", "rcta", "cam360", "heatedSeats", "ventSeats", "heatedWheel", "sunroof", "navigation", "thirdRow", "awd", "airSusp", "premiumAudio"], ac=TRUCK_AC, src="2020 LX 570")
toy("Lexus NX · 2020", ["lex_nx300", "lex_nx300h"], TSSP + ["bsm", "rcta", "awd"], pk=[P("Premium Package", 1500, None, "Heated/ventilated seats, moonroof", ["heatedSeats", "ventSeats", "sunroof"]), P("Navigation Package", 1700, None, "Navigation with Mark Levinson audio", ["navigation", "premiumAudio"])], src="2020 NX")
toy("Lexus RX · 2021", ["lex_rx350_21"], TSS2 + ["bsm", "rcta", "heatedSeats", "powerLiftgate", "awd"], pk=[P("Premium Package", 1000, None, "Moonroof, wood trim, NuLuxe seats", ["sunroof"]), P("Navigation Package", 1700, None, "12.3-in. navigation", ["navigation"]), P("Panoramic View Monitor", 800, None, "Surround camera", ["cam360"])], src="2021 RX 350")
D["Volvo XC90 · 2014"] = {"pk": [P("Technology Package", 2700, None, "Adaptive Cruise Control with Queue Assist, Collision Warning with Auto Brake, Lane Departure Warning, BLIS", ["acc", "aeb", "bsm"]), P("Climate Package", 900, None, "Heated seats and washer nozzles", ["heatedSeats"])],
  "op": [O("interior", "Rear Seat Entertainment", 1995, None, "Dual DVD screens", ["rearEntertainment"]), O("interior", "Navigation", 2120, None, "Volvo navigation", ["navigation"])], "wh": [W("18-in. Alloy", 0)], "int": [I("Off-Black leather", 0), I("Sandstone leather", 0)], "ac": SUV_AC,
  "std": {"xc90_14": ["sunroof", "powerLiftgate", "thirdRow", "awd", "premiumAudio"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "2014 XC90"}
D["Volvo XC60 · 2016"] = {"pk": [P("Technology Package", 2100, None, "Adaptive Cruise with Queue Assist, Pedestrian/Cyclist Detection, Lane Departure Warning, Active High Beam", ["acc", "lka", "autoHigh"]), P("Convenience Package", 1550, None, "Power liftgate, keyless drive, BLIS with Cross Traffic Alert", ["powerLiftgate", "bsm", "rcta"]),
  P("Climate Package", 800, None, "Heated front/rear seats, heated wheel", ["heatedSeats", "heatedRear", "heatedWheel"])], "op": [O("interior", "Harman Kardon audio", 800, None, "12-speaker Harman Kardon", ["premiumAudio"])], "wh": [W("18-in. Alloy", 0)], "int": [I("Off-Black leather", 0), I("Beechwood leather", 0)], "ac": SUV_AC,
  "std": {"xc60_16_t5": ["aeb", "sunroof", "awd", "navigation"], "xc60_16_t6": ["aeb", "sunroof", "awd", "navigation"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "2016 XC60"}
D["Volvo V60 Cross Country · 2017"] = {"pk": [P("Technology Package", 1800, None, "Adaptive Cruise, Lane Departure Warning, Driver Alert, Active High Beam", ["acc", "lka", "autoHigh"]), P("Convenience Package", 1200, None, "BLIS with Cross Traffic Alert, front/rear park assist", ["bsm", "rcta"])],
  "op": [O("interior", "Harman Kardon audio", 800, None, "Premium audio", ["premiumAudio"])], "wh": [W("18-in. Alloy", 0)], "int": [I("Off-Black leather", 0)], "ac": SUV_AC, "std": {"v60cc17": ["aeb", "sunroof", "awd", "heatedSeats"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "2017 V60 CC"}

# ---------------- Hyundai Sonata 2025, Infiniti
SON = ["aeb", "lka", "bsm", "rcta", "autoHigh", "acc", "pilot", "remoteStart"]
D["Hyundai Sonata · 2025"] = {"pk": [P("Convenience Package", 1500, ["hy_sonata_sel", "hy_sonata_hsel"], "Highway Driving Assist 2, surround view, panoramic roof, Bose audio", ["handsfree", "autoLC", "cam360", "panoRoof", "premiumAudio"])],
  "op": [O("exterior", "Sunroof", 900, ["hy_sonata_se"], "Power sunroof", ["sunroof"])], "wh": [W("16-in. Alloy", 0, ["hy_sonata_se"]), W("18-in. Alloy", 0, ["hy_sonata_sel", "hy_sonata_hsel"]), W("19-in. N Line", 0, ["hy_sonata_nl"])],
  "int": [I("Black cloth", 0, ["hy_sonata_se"]), I("Black H-Tex", 0, ["hy_sonata_sel", "hy_sonata_hsel"]), I("Black / Red N Line", 0, ["hy_sonata_nl"])], "ac": CAR_AC,
  "std": {"hy_sonata_se": SON, "hy_sonata_sel": SON + ["heatedSeats", "wirelessCharge", "awd"], "hy_sonata_nl": SON + ["heatedSeats", "ventSeats", "premiumAudio", "panoRoof", "cam360", "handsfree", "autoLC"], "hy_sonata_hsel": SON + ["heatedSeats", "wirelessCharge"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "hyundaiusa.com Sonata 2025"}
INF = ADAS_NEW + ["pilot", "rAeb", "heatedSeats", "remoteStart", "powerLiftgate", "wirelessCharge", "navigation", "awd"]
for G, pre, trims, third in [("Infiniti QX60 · 2027", "inf_qx60_", ["pure", "luxe", "sport", "auto"], True), ("Infiniti QX65 · 2027", "inf_qx65_", ["luxe", "sport", "auto"], False), ("Infiniti QX80 · 2027", "inf_qx80_", ["pure", "luxe", "sport", "auto"], True)]:
  D[G] = {"pk": [P("ProASSIST Package", 2000, [pre + "pure"] if "pure" in trims else [pre + trims[0]], "Surround view, front/rear parking sensors, rear automatic braking", ["cam360"]),
                 P("ProPILOT Assist 2.1 Package", 2550, [pre + "luxe", pre + "sport"], "Hands-free highway driving with lane change", ["handsfree", "autoLC"]), P("Premium Audio Package", 1100, None, "Bose Performance Series audio", ["premiumAudio"])],
          "op": [O("exterior", "Panoramic moonroof", 1300, [pre + "pure"] if "pure" in trims else None, "Panoramic roof", ["panoRoof"]), O("mechanical", "Towing Package", 700, None, "Hitch and trailer wiring", ["towPkg"], "hitch")],
          "wh": [W("20-in. Alloy", 0), W("22-in. Dark", 0, [pre + "sport", pre + "auto"])], "int": [I("Graphite leatherette", 0), I("Saddle Brown semi-aniline", 0, [pre + "auto"])], "ac": SUV_AC,
          "std": {pre + t: INF + (["thirdRow"] if third else []) + (["panoRoof", "ventSeats", "heatedWheel"] if t != "pure" else []) + (["handsfree", "autoLC", "cam360", "hud", "massageSeats", "premiumAudio"] if t == "auto" else []) for t in trims}, "nf": {}, "ty": None, "conf": "estimate", "src": "infinitiusa.com 2027"}

# ---------------- Corvette
VET = ["bsm", "rcta", "heatedSeats", "ventSeats", "wirelessCharge", "navigation", "remoteStart"]
for G, trims in [("Chevrolet Corvette · 2026", ["chv_c8_1lt", "chv_c8_2lt", "chv_c8_3lt", "chv_z06", "chv_z06_3lz"]), ("Chevrolet Corvette ZR1X · 2026", ["chv_zr1x", "chv_eray", "chv_zr1", "chv_eray_3lz", "chv_zr1_3lz"])]:
  D[G] = {"pk": [P("Z51 Performance Package", 6345, ["chv_c8_1lt", "chv_c8_2lt", "chv_c8_3lt"], "Performance exhaust, brakes, cooling, electronic LSD, Z51 suspension", ["sportExhaust", "perfBrakes", "eLsd"]),
                 P("Z07 Performance Package", 8995, ["chv_z06", "chv_z06_3lz", "chv_zr1", "chv_zr1_3lz"], "Carbon aero, carbon-ceramic brakes, Michelin Cup 2 R tires", ["perfBrakes", "spoilerAero"]),
                 P("Magnetic Selective Ride Control", 1895, ["chv_c8_1lt", "chv_c8_2lt", "chv_c8_3lt"], "Magnetic dampers", ["adaptiveDampers"]), P("Front Lift with memory", 2595, None, "GPS-memory nose lift", ["liftKitStd"])],
          "op": [O("exterior", "Visible carbon fiber roof panel", 2995, None, "Removable carbon roof", []), O("exterior", "Stinger stripe", 1095, None, "Hood stripe", [], "stripes"), O("interior", "Competition Sport bucket seats", 1995, None, "Racing buckets", ["sportSeats"])],
          "wh": [W("19/20-in. Bright Silver", 0), W("Black 5-spoke trident", 995), W("Carbon fiber wheels", 11995, ["chv_z06", "chv_z06_3lz", "chv_zr1", "chv_zr1_3lz", "chv_zr1x"])],
          "int": [I("Jet Black", 0), I("Adrenaline Red", 1495), I("Natural Dipped", 1495), I("Sky Cool Gray", 0)], "ac": SPORT_AC,
          "std": {k: VET + (["hud", "premiumAudio"] if k in ("chv_c8_2lt", "chv_c8_3lt", "chv_z06_3lz", "chv_eray_3lz", "chv_zr1_3lz", "chv_zr1x") else []) + (["awd"] if "eray" in k or k == "chv_zr1x" else []) + (["adaptiveDampers", "launchCtrl"] if not k.startswith("chv_c8") else []) for k in trims},
          "nf": {}, "ty": None, "conf": "estimate", "src": "chevrolet.com Corvette 2026 order guide"}

# ---------------- Porsche
POR = ["bsm", "rcta", "aeb", "lka", "autoHigh", "heatedSeats", "navigation", "wirelessCharge"]
def porsche(G, trims, ev=False, suv=False):
  D[G] = {"pk": [P("Premium Package", 4900, None, "Lane Change Assist, Surround View, ventilated seats, ambient lighting, soft-close doors", ["cam360", "ventSeats", "ambient", "softClose"]),
                 P("InnoDrive with Adaptive Cruise", 2940, None, "Adaptive cruise with Active Lane Keeping and predictive speed", ["acc", "pilot"]), P("Sport Chrono Package", 2890, None, "Mode switch with Sport Response, launch control, track app", ["launchCtrl"]),
                 P("Burmester High-End Surround Sound", 6580, None, "Burmester audio", ["premiumAudio"])] + ([P("Off-Road Package", 3500, None, "Raised air suspension, underbody protection", ["offroad"])] if suv else []),
          "op": [O("mechanical", "Porsche Ceramic Composite Brakes", 9210, None, "PCCB carbon-ceramic brakes", ["perfBrakes"]), O("mechanical", "Rear-axle steering", 2490, None, "Up to 2.8° rear steer", ["steerByWire"]),
                 O("mechanical", "PASM Sport Suspension", 1100, None, "Adaptive dampers lowered 10 mm", ["adaptiveDampers"]), O("exterior", "Panoramic roof", 2100, None, "Fixed glass roof", ["panoRoof"]),
                 O("mechanical", "Sport Exhaust System", 3600, None, "Switchable sport exhaust", ["sportExhaust"])] + ([O("interior", "Head-up display", 1820, None, "Full-color HUD", ["hud"])] if True else []) + ([O("mechanical", "Trailer hitch", 1100, None, "Electric fold-out hitch", ["towPkg"], "hitch")] if suv else []),
          "wh": [W("19/20-in. Carrera/Macan wheel", 0), W("20/21-in. RS Spyder Design", 3500), W("21-in. Exclusive Design forged", 5500)],
          "int": [I("Black leatherette/leather", 0), I("Black/Bordeaux Red two-tone", 4800), I("Truffle Brown Club Leather", 6200), I("Race-Tex Alcantara", 2900)], "ac": (EV_AC if ev else SPORT_AC) + ([A("Roof Transport System", 650, "Roof cross bars", "crossbars")] if suv else []),
          "std": {k: POR + (["awd"] if ("4" in k or suv or "_t" in k or "ts" in k or "ev" in k) else []) + (["heatPump"] if ev else []) + (["airSusp"] if suv and ("gts" in k or "teh" in k or "evt" in k) else []) for k in trims}, "nf": {}, "ty": None, "conf": "estimate", "src": "porsche.com configurator 2026"}
porsche("Porsche 911 · 2026", ["por_911_c", "por_911_ct", "por_911_s", "por_911_4s", "por_911_gts", "por_911_4gts", "por_911_gt3", "por_911_ts"])
porsche("Porsche 911 Cabriolet · 2026", ["por_911_cab", "por_911_4sc"]); porsche("Porsche 911 Targa · 2026", ["por_911_t4", "por_911_t4s"])
porsche("Porsche 718 Cayman · 2025", ["por_718_c", "por_718_s", "por_718_gts", "por_718_gt4rs"]); porsche("Porsche 718 Boxster · 2025", ["por_718_b"])
porsche("Porsche Panamera · 2026", ["por_panamera", "por_panamera4", "por_panamera_4eh", "por_panamera_4seh", "por_panamera_gts", "por_panamera_teh", "por_panamera_tseh"])
porsche("Porsche Cayenne · 2026", ["por_cayenne", "por_cayenne_s", "por_cayenne_eh", "por_cayenne_gts", "por_cayenne_teh"], suv=True); porsche("Porsche Cayenne Coupe · 2026", ["por_cayenne_cp", "por_cayenne_cps"], suv=True)
porsche("Porsche Macan · 2026", ["por_macan", "por_macan_t", "por_macan_s", "por_macan_gts"], suv=True); porsche("Porsche Macan Electric · 2026", ["por_macan_ev", "por_macan_evr", "por_macan_ev4s", "por_macan_evt"], ev=True, suv=True)
porsche("Porsche Taycan · 2026", ["por_taycan", "por_taycan4", "por_taycan_4s", "por_taycan_gts", "por_taycan_t", "por_taycan_ts", "por_taycan_tgt"], ev=True)
porsche("Porsche Taycan Cross Turismo · 2026", ["por_taycan_ct", "por_taycan_ct4s"], ev=True, suv=True); porsche("Porsche Cayenne Electric · 2026", ["por_cayenne_ev", "por_cayenne_evt"], ev=True, suv=True); porsche("Porsche Cayenne Coupe Electric · 2026", ["por_cayenne_evcp"], ev=True, suv=True)

# ---------------- BMW 2011, Lincoln 2003, Honda 2019, VW 2018/19, Ford Explorer 2020
B11 = ["navigation", "heatedSeats", "sunroof"]
for G, trims in [("BMW 5 Series · 2011", ["bmw_535i_11", "bmw_528i_11", "bmw_535ix_11", "bmw_550i_11", "bmw_550ix_11"]), ("BMW 7 Series · 2011", ["bmw_ah7_11", "bmw_740i_11", "bmw_750i_11", "bmw_750ix_11", "bmw_760li_11", "bmw_740li_11", "bmw_750li_11", "bmw_750lix_11", "bmw_alpb7_11"])]:
  D[G] = {"pk": [P("Driver Assistance Package", 1350, None, "Lane Departure Warning, Active Blind Spot Detection, Side and Top View cameras", ["bsm", "cam360"]), P("Active Cruise Control", 2400, None, "Active Cruise Control with Stop & Go", ["acc"]),
                 P("Premium Sound Package", 1900, None, "Bang & Olufsen audio" if "7" in G else "Harman Kardon audio", ["premiumAudio"]), P("Cold Weather Package", 1000, None, "Heated wheel, heated rear seats", ["heatedWheel", "heatedRear"]), P("Head-Up Display", 1300, None, "Color HUD", ["hud"]),
                 P("Night Vision with Pedestrian Detection", 2600, None, "Infrared night vision", ["nightVision"])],
          "op": [O("interior", "Rear entertainment", 2200, None, "Dual rear screens", ["rearEntertainment"]), O("mechanical", "Integral Active Steering", 1750, None, "Rear-wheel steering", ["steerByWire"])], "wh": [W("18-in. Alloy", 0), W("19-in. M", 1300)],
          "int": [I("Black Dakota leather", 0), I("Oyster Nappa", 0)], "ac": OLD_AC, "std": {k: B11 + (["awd"] if k.endswith("x_11") or "lix" in k else []) + (["premiumAudio", "ventSeats"] if "7" in G else []) for k in trims}, "nf": {"nightVision": ["Night Vision", "Infrared camera view ahead."]}, "ty": None, "conf": "estimate", "src": "2011 BMW order guides"}
D["Lincoln Town Car · 2003"] = {"pk": [P("Ultimate Package", 2500, None, "Power moonroof, heated seats, premium audio", ["sunroof", "heatedSeats", "premiumAudio"])], "op": [O("interior", "Navigation (dealer)", 2000, None, "DVD navigation", ["navigation"])],
  "wh": [W("17-in. Alloy", 0)], "int": [I("Light Parchment leather", 0), I("Dark Stone leather", 0)], "ac": OLD_AC, "std": {"lin_towncar03": ["heatedSeats"]}, "nf": {}, "ty": None, "conf": "estimate", "src": "2003 Town Car brochure"}
HS = ["aeb", "lka", "acc", "pilot", "autoHigh"]
D["Honda CR-V · 2019"] = {"pk": [P("Protection Package", 400, None, "Floor mats, splash guards, door edge film", [])], "op": [O("mechanical", "Tow hitch", 450, None, "1,500-lb towing", ["towPkg"], "hitch")],
  "wh": [W("17-in. Alloy", 0, ["honda_crv19_lx", "honda_crv19_lxa"]), W("18-in. Alloy", 0, ["honda_crv19_ex", "honda_crv19_exa", "honda_crv19_exl", "honda_crv19_exlf"]), W("19-in. Alloy", 0, ["honda_crv19_tour", "honda_crv19_tourf"])],
  "int": [I("Black cloth", 0, ["honda_crv19_lx", "honda_crv19_lxa", "honda_crv19_ex", "honda_crv19_exa"]), I("Black leather", 0, ["honda_crv19_exl", "honda_crv19_exlf", "honda_crv19_tour", "honda_crv19_tourf"]), I("Ivory leather", 0, ["honda_crv19_exl", "honda_crv19_tour"])], "ac": SUV_AC,
  "std": {"honda_crv19_lx": [], "honda_crv19_lxa": ["awd"], "honda_crv19_ex": HS + ["bsm", "heatedSeats", "sunroof", "remoteStart"], "honda_crv19_exa": HS + ["bsm", "heatedSeats", "sunroof", "remoteStart", "awd"], "honda_crv19_exl": HS + ["bsm", "heatedSeats", "sunroof", "remoteStart", "powerLiftgate", "premiumAudio", "awd"],
          "honda_crv19_exlf": HS + ["bsm", "heatedSeats", "sunroof", "remoteStart", "powerLiftgate", "premiumAudio"], "honda_crv19_tour": HS + ["bsm", "heatedSeats", "sunroof", "remoteStart", "handsfreeLiftgate", "powerLiftgate", "premiumAudio", "navigation", "awd"], "honda_crv19_tourf": HS + ["bsm", "heatedSeats", "sunroof", "remoteStart", "handsfreeLiftgate", "powerLiftgate", "premiumAudio", "navigation"]},
  "nf": {}, "ty": None, "conf": "estimate", "src": "2019 Honda CR-V; Honda Sensing not on LX"}
D["Volkswagen Golf Alltrack · 2019"] = {"pk": [P("Driver Assistance Package", 1295, ["vw_alltrack19_se", "vw_alltrack19_semt"], "Adaptive Cruise, Lane Assist, Park Distance Control, Light Assist", ["acc", "lka", "autoHigh"]), P("Lighting Package", 995, ["vw_alltrack19_se", "vw_alltrack19_semt"], "LED headlights with AFS", ["cornering"])],
  "op": [O("mechanical", "Tow hitch", 450, None, "Hitch receiver", ["towPkg"], "hitch")], "wh": [W("17-in. Alloy", 0), W("18-in. Valley", 0, ["vw_alltrack19_sel"])], "int": [I("Titan Black V-Tex", 0), I("Titan Black leather", 0, ["vw_alltrack19_sel"])], "ac": SUV_AC,
  "std": {"vw_alltrack19_s": ["aeb", "bsm", "rcta", "heatedSeats", "awd"], "vw_alltrack19_smt": ["heatedSeats", "awd"], "vw_alltrack19_se": ["aeb", "bsm", "rcta", "heatedSeats", "awd", "panoRoof", "premiumAudio"], "vw_alltrack19_semt": ["heatedSeats", "awd", "panoRoof", "premiumAudio"], "vw_alltrack19_sel": ["aeb", "bsm", "rcta", "acc", "lka", "autoHigh", "heatedSeats", "awd", "panoRoof", "premiumAudio", "navigation"]},
  "nf": {}, "ty": None, "conf": "estimate", "src": "2019 Golf Alltrack"}
ATL = ["aeb", "bsm", "rcta", "thirdRow"]
D["Volkswagen Atlas · 2018"] = {"pk": [P("Driver Assistance Package", 995, ["vw_atlas18_se", "vw_atlas18_s6"], "Adaptive Cruise Control, Lane Assist, Park Distance Control", ["acc", "lka"]), P("Technology Package", 1800, ["vw_atlas18_se", "vw_atlas18_set"], "Digital Cockpit, power liftgate, Light Assist", ["powerLiftgate", "autoHigh"])],
  "op": [O("interior", "Second-row captain's chairs", 695, None, "6-seat layout", ["captains"]), O("mechanical", "Tow package", 550, ["vw_atlas18_se", "vw_atlas18_selp", "vw_atlas18_set", "vw_atlas18_sel"], "5,000-lb towing", ["towPkg"], "hitch")],
  "wh": [W("18-in. Alloy", 0), W("20-in. Alloy", 0, ["vw_atlas18_selp", "vw_atlas18_sel"])], "int": [I("Titan Black cloth", 0, ["vw_atlas18_s", "vw_atlas18_s6"]), I("Titan Black V-Tex", 0), I("Saddle Brown leather", 0, ["vw_atlas18_selp"])], "ac": TRUCK_AC,
  "std": {"vw_atlas18_s": ATL, "vw_atlas18_s6": ATL + ["awd"], "vw_atlas18_se": ATL + ["heatedSeats", "remoteStart", "awd"], "vw_atlas18_set": ATL + ["heatedSeats", "remoteStart", "awd", "acc", "lka", "powerLiftgate", "autoHigh"], "vw_atlas18_sel": ATL + ["heatedSeats", "remoteStart", "awd", "acc", "lka", "powerLiftgate", "panoRoof", "autoHigh"],
          "vw_atlas18_selp": ATL + ["heatedSeats", "ventSeats", "heatedWheel", "remoteStart", "awd", "acc", "lka", "powerLiftgate", "panoRoof", "premiumAudio", "navigation", "cam360", "autoHigh", "autopark"], "vw_atlas18_le": ATL},
  "nf": {}, "ty": None, "conf": "estimate", "src": "2018 VW Atlas"}
EX = ["aeb", "lka", "bsm", "rcta", "autoHigh", "remoteStart", "thirdRow"]
D["Ford Explorer · 2020"] = {"pk": [P("Co-Pilot360 Assist+", 995, ["ex20_xlt"], "Adaptive Cruise with Stop & Go and Lane Centering, Evasive Steering Assist, Speed Sign Recognition", ["acc", "pilot"]),
  P("Premium Technology Package", 995, ["ex20_lim", "ex20_limh", "ex20_st"], "10.1-in. portrait screen, B&O Unleashed audio, 360 camera", ["premiumAudio", "cam360"]), P("Class III Trailer Tow Package", 795, None, "5,300-lb towing, hitch", ["towPkg"])],
  "op": [O("exterior", "Twin-panel moonroof", 1595, ["ex20_xlt", "ex20_lim", "ex20_limh", "ex20_st"], "Panoramic moonroof", ["panoRoof"]), O("interior", "Second-row captain's chairs", 595, None, "6-seat layout", ["captains"]), O("mechanical", "Intelligent 4WD", 2000, ["ex20_base", "ex20_xlt", "ex20_lim", "ex20_limh"], "4WD with Terrain Management", ["awd"])],
  "wh": [W("18-in. Alloy", 0, ["ex20_base"]), W("20-in. Alloy", 0, ["ex20_xlt", "ex20_lim", "ex20_limh"]), W("21-in. ST", 0, ["ex20_st"]), W("21-in. Platinum", 0, ["ex20_plat"])], "int": [I("Ebony cloth", 0, ["ex20_base", "ex20_xlt"]), I("Ebony leather", 0), I("Sandstone leather", 0, ["ex20_lim", "ex20_plat"])], "ac": TRUCK_AC,
  "std": {"ex20_base": EX, "ex20_xlt": EX + ["heatedSeats"], "ex20_lim": EX + ["heatedSeats", "ventSeats", "heatedWheel", "acc", "pilot", "powerLiftgate", "premiumAudio", "navigation"], "ex20_limh": EX + ["heatedSeats", "ventSeats", "heatedWheel", "acc", "pilot", "powerLiftgate", "premiumAudio", "navigation"],
          "ex20_st": EX + ["heatedSeats", "acc", "pilot", "awd", "powerLiftgate", "perfBrakes"], "ex20_plat": EX + ["heatedSeats", "ventSeats", "massageSeats", "heatedWheel", "acc", "pilot", "cam360", "panoRoof", "premiumAudio", "navigation", "awd", "powerLiftgate", "autopark"]},
  "nf": {}, "ty": None, "conf": "estimate", "src": "2020 Ford Explorer order guide"}

for g in D: D[g]["full"] = True
out = "/*BDATA_MORE*/Object.assign(BDATA," + json.dumps(D, ensure_ascii=True, separators=(",", ":")) + ");/*BDATA_MORE_END*/"
open(os.path.join(os.path.dirname(__file__), "..", "..", "src", "bdata_more.js"), "w").write(out)
print(len(D), "groups,", len(out), "bytes")
