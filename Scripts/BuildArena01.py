"""Build the medieval Arena01 in Unreal Editor 4.27.2 using its Python API."""
import math
import random

import unreal as ue

MAP = "/Game/TowerDefense/Maps/L_TD_Arena01"
BACKUP = MAP + "_Backup"
FOLDER = "Cenario_Arena01"
TAG = "TD_Arena01_Generated"
BLUEPRINT = "/Game/TowerDefense/Blueprints/BP_BuildPedestal"
COLLISION = ue.CollisionChannel.ECC_BUILD_INTERACT
PALETTE = {
    "Grama": ((0.19, 0.39, 0.042), 0.91),
    "Pista": ((0.54, 0.30, 0.113), 0.92),
    "Agua": ((0.021, 0.28, 0.54), 0.34),
    "Rocha": ((0.205, 0.164, 0.126), 0.94),
    "Madeira": ((0.255, 0.111, 0.043), 0.86),
    "TorrePedra": ((0.36, 0.37, 0.36), 0.85),
    "DetalheAzul": ((0.026, 0.104, 0.34), 0.67),
}
PADS = [(-1040, 645), (-675, 65), (-230, -485), (445, 20), (1240, -120)]
SHORE = [
    (-1300, -1750, 1460), (-1200, -2030, 1780), (-1100, -2180, 1970),
    (-1000, -2270, 2140), (-900, -2240, 2220), (-800, -2320, 2280),
    (-700, -2320, 2240), (-600, -2250, 2320), (-500, -2300, 2340),
    (-400, -2360, 2320), (-300, -2340, 2380), (-200, -2360, 2390),
    (-100, -2370, 2350), (0, -2350, 2380), (100, -2370, 2370),
    (200, -2320, 2310), (300, -2330, 2340), (400, -2260, 2310),
    (500, -2310, 2320), (600, -2230, 2270), (700, -2240, 2250),
    (800, -2180, 2220), (900, -2160, 2160), (1000, -2050, 2110),
    (1100, -1960, 1930), (1200, -1690, 1790), (1300, -1280, 1520),
]
ROAD = [
    [(-2110, 0), (-1880, 0), (-1640, 0)],
    [(-1210, 30), (-975, 345), (-570, 470), (-265, 360), (-85, 30),
     (90, -325), (425, -375), (755, -240), (870, 70), (1120, 245),
     (1450, 235), (1610, 395), (1610, 620)],
]
level = ue.EditorLevelLibrary
assets = ue.EditorAssetLibrary
rng = random.Random(412701)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def vector(x, north, z):
    return ue.Vector(x, -north, z)


def move(actor, location):
    def distance_squared():
        difference = actor.get_actor_location() - location
        return difference.dot(difference)

    if distance_squared() > 0.0001:
        actor.set_actor_location(location, False, True)
        require(distance_squared() <= 0.0001,
                "Could not move " + actor.get_actor_label())


def rotation(yaw=0, pitch=0, roll=0):
    return ue.Rotator(pitch=pitch, yaw=-yaw, roll=roll)


def build_material(key):
    name = "M_" + key
    path = "/Game/Materials/" + name
    if assets.does_asset_exist(path):
        material = assets.load_asset(path)
        require(isinstance(material, ue.Material), "Expected Material at " + path)
        if key == "Agua":
            require(material.get_editor_property("blend_mode").value == 0, "Existing water is not opaque")
        return material
    material = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        name, "/Game/Materials", ue.Material, ue.MaterialFactoryNew())
    require(material is not None, "Cannot create " + path)
    color, roughness = PALETTE[key]
    library = ue.MaterialEditingLibrary
    base = library.create_material_expression(material, ue.MaterialExpressionConstant3Vector, -360, 0)
    base.set_editor_property("constant", ue.LinearColor(*color, 1))
    rough = library.create_material_expression(material, ue.MaterialExpressionConstant, -360, 180)
    rough.set_editor_property("r", roughness)
    require(library.connect_material_property(base, "", ue.MaterialProperty.MP_BASE_COLOR), "Base Color connection")
    require(library.connect_material_property(rough, "", ue.MaterialProperty.MP_ROUGHNESS), "Roughness connection")
    if key == "Agua":
        require(material.get_editor_property("blend_mode").value == 0, "New water is not opaque")
        glow = library.create_material_expression(material, ue.MaterialExpressionConstant3Vector, -360, 350)
        glow.set_editor_property("constant", ue.LinearColor(0.005, 0.049, 0.1, 1))
        require(library.connect_material_property(glow, "", ue.MaterialProperty.MP_EMISSIVE_COLOR), "Water color connection")
    library.recompile_material(material)
    require(assets.save_loaded_asset(material, False), "Cannot save " + path)
    return material


def spline_samples(knots):
    """Sample Catmull-Rom curves with short chords to keep adjacent road pieces joined."""
    points = []
    for index, (b, c) in enumerate(zip(knots, knots[1:])):
        a = knots[max(index - 1, 0)]
        d = knots[min(index + 2, len(knots) - 1)]
        steps = max(2, math.ceil(math.hypot(c[0] - b[0], c[1] - b[1]) / 87))
        for step in range(steps):
            t = step / steps
            points.append(tuple(
                (2 * q + (r - p)*t + (2*p - 5*q + 4*r - s)*t*t + (-p + 3*q - 3*r + s)*t*t*t) / 2
                for p, q, r, s in zip(a, b, c, d)))
    return points + [knots[-1]]


class Arena:
    def __init__(self):
        self.world = level.get_editor_world()
        require(self.world.get_outermost().get_name() == MAP, "Open the Arena01 source map first")
        require(not level.get_pie_worlds(False), "Stop PIE before building")
        require(ue.SystemLibrary.get_engine_version().startswith("4.27.2"), "UE 4.27.2 required")
        registry = ue.AssetRegistryHelpers.get_asset_registry()
        require(registry.get_asset_by_object_path(BACKUP + ".L_TD_Arena01_Backup").is_valid(),
                "Verified map backup is required")
        actors = level.get_all_level_actors()
        self.actors = {a.get_actor_label(): a for a in actors}
        require(len(self.actors) == len(actors), "Duplicate labels in source arena")
        self.pedestal_class = assets.load_blueprint_class(BLUEPRINT)
        require(self.pedestal_class is not None, "Pedestal class is missing")
        self.camera = self.actors["ArenaCamera"]
        require(isinstance(self.camera, ue.CameraActor) and self.camera.get_auto_activate_player_index() == 0,
                "Expected original Player 0 camera")
        require(self.camera.get_editor_property("camera_component").get_editor_property("field_of_view") == 70,
                "Expected original camera FOV of 70")
        self.originals = [self.actors["Pedestal_01"], self.actors["Pedestal_02"]]
        self.original_visuals = [self.actors[a.get_actor_label() + "_Visual"] for a in self.originals]
        expected = {"Pedestal_%02d" % n for n in range(1, 6)}
        for actor in actors:
            if actor.get_class() == self.pedestal_class:
                require(actor.get_actor_label() in expected, "Unexpected pedestal in source arena")
                if actor not in self.originals:
                    require(actor.actor_has_tag(TAG), "Unowned pedestal " + actor.get_actor_label())
                self.check_box(actor)
        for pedestal, visual in zip(self.originals, self.original_visuals):
            require(pedestal.get_class() == self.pedestal_class, "Unexpected original pedestal class")
            require(isinstance(visual, ue.StaticMeshActor), "Unexpected original pedestal visual class")
            require(visual.get_attach_parent_actor() in (None, pedestal), "Unexpected pedestal visual attachment")
        self.template = self.visual_signature(self.original_visuals[0])
        require(self.visual_signature(self.original_visuals[1]) == self.template,
                "Pedestal visuals differ; a common template cannot be inferred")
        require(self.template[0].get_path_name() == "/Engine/BasicShapes/Cube.Cube", "Unexpected pedestal mesh")
        require(str(self.template[3]) == "NoCollision", "Unexpected pedestal visual collision")
        for key in PALETTE:
            path = "/Game/Materials/M_" + key
            if assets.does_asset_exist(path):
                existing = assets.load_asset(path)
                require(isinstance(existing, ue.Material), "Material path is occupied: " + path)
                if key == "Agua":
                    require(existing.get_editor_property("blend_mode").value == 0, "Existing water is not opaque")
        self.meshes = {name: assets.load_asset("/Engine/BasicShapes/" + name)
                       for name in ("Cube", "Cylinder", "Plane", "Cone")}
        require(all(self.meshes.values()), "An Engine BasicShape could not be loaded")
        self.created = {}
        self.samples = [spline_samples(section) for section in ROAD]

    @staticmethod
    def visual_signature(actor):
        comp = actor.get_component_by_class(ue.StaticMeshComponent)
        scale = actor.get_actor_scale3d()
        return (comp.get_editor_property("static_mesh"),
                tuple(comp.get_material(i) for i in range(comp.get_num_materials())),
                (scale.x, scale.y, scale.z), comp.get_collision_profile_name())

    @staticmethod
    def check_box(actor):
        box = actor.get_component_by_class(ue.BoxComponent)
        require(box is not None and box.get_collision_enabled().value == 1
                and box.get_collision_response_to_channel(COLLISION).value == 2,
                "Wrong box collision on " + actor.get_actor_label())
        return box

    def actor(self, label, cls, location, orient):
        actor = self.actors.get(label)
        if actor is None:
            actor = level.spawn_actor_from_class(cls, location, orient)
            require(actor is not None, "Spawn failed for " + label)
            actor.set_actor_label(label)
            actor.set_editor_property("tags", [ue.Name(TAG)])
            self.actors[label] = actor
        else:
            require(actor.actor_has_tag(TAG), "Actor label already owned: " + label)
            require(actor.get_class() == (cls.static_class() if isinstance(cls, type) else cls),
                    "Unexpected class for " + label)
            if actor.get_actor_location() != location:
                move(actor, location)
            actor.set_actor_rotation(orient, True)
        actor.set_folder_path(FOLDER)
        self.created[label] = actor
        return actor

    def piece(self, name, shape, xyz, size, material, yaw=0, pitch=0, roll=0, ground=False):
        actor = self.actor("Arena01_" + name, ue.StaticMeshActor, vector(*xyz), rotation(yaw, pitch, roll))
        component = actor.get_component_by_class(ue.StaticMeshComponent)
        component.set_static_mesh(self.meshes[shape])
        actor.set_actor_scale3d(ue.Vector(*(side / 100 for side in size)))
        component.set_material(0, self.materials[material])
        component.set_collision_profile_name("BlockAll" if ground else "NoCollision", False)
        if component.get_collision_response_to_channel(COLLISION).value != 0:
            component.set_collision_response_to_channel(COLLISION, ue.CollisionResponse.cast(0))
        return actor

    def beam(self, name, a, b, width, height, material, overlap=0, ground=False):
        dx, dn = b[0] - a[0], b[1] - a[1]
        return self.piece(name, "Cube", tuple((x + y)/2 for x, y in zip(a, b)),
                          (math.hypot(dx, dn) + overlap, width, height), material,
                          yaw=math.degrees(math.atan2(dn, dx)), ground=ground)

    def terrain(self):
        self.piece("Sea", "Plane", (0, 0, -430), (13000, 13000, 100), "Agua")
        for row, (n, west, east) in enumerate(SHORE):
            river = -1440 + 54 * math.sin(n / 330)
            for side, left, right in (("W", west, river - 128), ("E", max(west, river + 128), east)):
                if right - left < 55:
                    continue
                center = (right + left) / 2
                self.piece("Cliff_%s_%02d" % (side, row), "Cube", (center, n, -217),
                           (right - left, 101, 420), "Rocha")
                self.piece("Grass_%s_%02d" % (side, row), "Cube", (center, n, -9),
                           (right - left, 100, 18), "Grama", ground=True)
                for rim, x in (("L", left), ("R", right)):
                    river_edge = (side, rim) in (("W", "R"), ("E", "L"))
                    if river_edge:
                        x += -38 if side == "W" else 38
                    self.piece("Crag_%s%s_%02d" % (side, rim, row), "Cube",
                               (x, n + rng.uniform(-22, 22), -211 + rng.uniform(-22, 22)),
                               (rng.uniform(70, 155), rng.uniform(75, 155), rng.uniform(260, 380)),
                               "Rocha", yaw=rng.uniform(-31, 31),
                               roll=rng.uniform(-11, 11) * (0.4 if river_edge else 1))
            if row % 2 == 0 and n < -1000:
                for i, x in enumerate(range(int(west) + 30, int(east), 260)):
                    if abs(x - river) < 150:
                        continue
                    self.piece("ShoreStone_%02d_%02d" % (row, i), "Cube", (x, n - 55, -261),
                               (155, 175, rng.uniform(230, 365)), "Rocha", yaw=rng.uniform(-45, 45),
                               roll=rng.uniform(-14, 14))

    def stream(self):
        tiers = [(1290, 760, -18), (760, 360, -42), (360, -470, -77),
                 (-470, -880, -110), (-880, -1240, -158), (-1240, -1400, -418)]
        for i, (north, south, z) in enumerate(tiers):
            for j in range(math.ceil((north - south) / 80)):
                n = north - j*80
                length = min(80, n - south)
                mid = n - length/2
                x = -1440 + 54 * math.sin(mid / 330)
                self.piece("Stream_%d_%02d" % (i, j), "Cube", (x, mid, z),
                           (269, length+5, 12), "Agua")
            if i + 1 < len(tiers):
                lower_z = tiers[i + 1][2]
                x = -1440 + 54 * math.sin(south / 330)
                self.piece("Falls_%d" % i, "Cube", (x, south, (z + lower_z) / 2),
                           (257, 14, z - lower_z + 12), "Agua")
                for j, offset in enumerate((-76, -30, 19, 66)):
                    self.piece("Rapids_%d_%d" % (i, j), "Cube",
                               (x+offset, south-22-j*4, lower_z+8), (18, 52, 4), "TorrePedra", yaw=j*11-14)

    def road(self):
        for section, points in enumerate(self.samples):
            for i, (x, n) in enumerate(points):
                self.piece("PathJoint_%d_%02d" % (section, i), "Cylinder", (x,n,4.5),
                           (216,216,7), "Pista")
                if i == 0:
                    continue
                px, pn = points[i-1]
                self.beam("Path_%d_%02d" % (section, i), (px,pn,4), (x,n,4),
                          216, 7, "Pista", overlap=11)
                dx, dn = x-px, n-pn
                length = math.hypot(dx,dn)
                for side in (-1,1):
                    self.piece("Curb_%d_%02d_%s" % (section, i, "L" if side < 0 else "R"),
                               "Cube", ((x+px)/2 - side*dn/length*110, (n+pn)/2 + side*dx/length*110, 10),
                               (length*0.91, 21, 19), "TorrePedra", yaw=math.degrees(math.atan2(dn,dx)))

    def bridge(self):
        for i in range(13):
            self.piece("BridgePlank_%02d" % i, "Cube", (-1650 + i*35, 10 + i*1.7, 16),
                       (36, 224, 18), "Madeira", ground=True)
        for side, n in enumerate((-111, 133)):
            self.beam("BridgeRail_%d" % side, (-1660,n,60), (-1225,n,60), 17, 20, "Madeira")
            for i, x in enumerate((-1657,-1515,-1370,-1230)):
                self.piece("BridgePost_%d_%d" % (side,i), "Cube", (x,n,40), (28,26,92), "Madeira")

    def buildings(self):
        x,n = -910,940
        self.piece("HousePlinth", "Cube", (x,n,16), (346,284,32), "Rocha")
        self.piece("HouseWalls", "Cube", (x,n,104), (319,250,176), "TorrePedra")
        for i, offset in enumerate((-75,75)):
            self.piece("HouseRoof_%d" % i, "Cube", (x+offset,n,231),
                       (197,304,24), "DetalheAzul", pitch=29 if i == 0 else -29)
        self.beam("HouseRoofRidge", (x,n-163,277), (x,n+163,277), 22, 20, "Madeira")
        self.piece("HouseChimney", "Cube", (x+107,n+67,272), (49,51,136), "Rocha")
        self.piece("HouseChimneyCap", "Cube", (x+107,n+67,342), (66,68,13), "TorrePedra")
        for i, offset in enumerate((-145,-62,62,145)):
            self.piece("HouseBeam_%d" % i, "Cube", (x+offset,n-128,112), (20,16,176), "Madeira")
        for i,z in enumerate((40,186)):
            self.beam("HouseCross_%d" % i, (x-161,n-130,z), (x+161,n-130,z), 18, 18, "Madeira")
        self.piece("HouseDoor", "Cube", (x,n-132,77), (66,15,103), "Madeira")
        for i, offset in enumerate((-103,103)):
            self.piece("HouseWindow_%d" % i, "Cube", (x+offset,n-135,118), (40,11,49), "DetalheAzul")
        self.piece("HouseStep", "Cube", (x,n-151,11), (111,71,22), "TorrePedra")

        x,n = 1610,835
        for key, z, size in (
                ("FortCourt",16,(450,432,32)), ("FortPlinth",54,(320,320,61)),
                ("FortBody",227,(252,252,315)), ("FortBand",367,(288,288,31)),
                ("FortCrown",395,(324,324,43))):
            self.piece(key, "Cylinder", (x,n,z), size, "TorrePedra")
        for i in range(10):
            a = i*2*math.pi/10
            self.piece("FortMerlon_%02d" % i, "Cube",
                       (x+143*math.cos(a),n+143*math.sin(a),439), (42,57,66),
                       "TorrePedra", yaw=math.degrees(a))
        self.piece("FortBlueRoof", "Cone", (x,n,462), (176,176,150), "DetalheAzul")
        self.piece("FortFinial", "Cylinder", (x,n,555), (12,12,58), "Madeira")
        self.piece("FortFlag", "Cube", (x+36,n,570), (65,10,31), "DetalheAzul")
        self.piece("FortGate", "Cube", (x,n-128,110), (76,17,115), "Madeira")
        self.piece("FortBanner", "Cube", (x,n-130,259), (68,14,149), "DetalheAzul")
        self.piece("FortBannerMark", "Cube", (x,n-139,269), (22,7,55), "TorrePedra", pitch=27)
        for i in range(4):
            self.piece("FortSteps_%d" % i, "Cube", (x,n-241+i*24,9+i*7),
                       (106,29,18+i*14), "TorrePedra")

    def decoration(self):
        trees = [(-2040,-780),(-1910,-545),(-2170,-245),(-2140,380),(-2000,630),
                 (-1840,844),(-1650,1040),(-1220,1080),(-535,1010),(-303,1150),
                 (-80,922),(270,1090),(550,850),(830,1080),(1060,850),
                 (1220,1100),(1860,1110),(2030,850),(2080,505),(2170,205),
                 (1970,-210),(2070,-660),(1810,-900),(1540,-1110),(1150,-925),
                 (876,-1070),(480,-925),(193,-1100),(-180,-930),(-460,-1090),
                 (-760,-880),(-990,-1050),(-1190,-815),(-1110,-420),(-720,-535)]
        for i,(x,n) in enumerate(trees):
            h = rng.uniform(0.75,1.14)
            self.piece("TreeTrunk_%02d" % i, "Cylinder", (x,n,57*h),
                       (32*h,32*h,118*h), "Madeira")
            for tier in range(3):
                size = (178-37*tier)*h
                self.piece("TreeCrown_%02d_%d" % (i,tier), "Cone", (x,n,(126+55*tier)*h),
                           (size,size,(124-17*tier)*h), "Grama", yaw=i*41+tier*21)
        fence_runs = [((-1260,780),(-1040,747),(-610,759),(-410,873)),
                      ((-1190,-650),(-1040,-734),(-725,-770),(-562,-882)),
                      ((-95,-824),(193,-861),(510,-809),(746,-744)),
                      ((1075,705),(1220,743),(1330,760)), ((1870,604),(2050,562),(2150,445))]
        for f, nodes in enumerate(fence_runs):
            for seg, (a,b) in enumerate(zip(nodes,nodes[1:])):
                splits = max(1, math.ceil(math.dist(a,b) / 139)) if hasattr(math,"dist") else max(
                    1, math.ceil(math.hypot(b[0]-a[0],b[1]-a[1]) / 139))
                stops = [(a[0]+(b[0]-a[0])*i/splits,a[1]+(b[1]-a[1])*i/splits) for i in range(splits+1)]
                for i,(x,n) in enumerate(stops[:-1] if seg < len(nodes)-2 else stops):
                    self.piece("FencePost_%d_%d_%d" % (f,seg,i), "Cube", (x,n,43),
                               (24,24,87), "Madeira", yaw=f*13)
                for i,(first,last) in enumerate(zip(stops,stops[1:])):
                    for j,z in enumerate((29,59)):
                        self.beam("FenceRail_%d_%d_%d_%d" % (f,seg,i,j), (*first,z), (*last,z),
                                  13, 15, "Madeira", overlap=4)
        scenery = [(-1970,250),(-1860,-230),(-1190,548),(-1110,-685),(-795,-325),
                   (-570,655),(-475,-695),(-295,820),(-124,-720),(147,640),
                   (388,698),(605,515),(975,525),(1340,548),(1910,690),
                   (1840,130),(1740,-420),(1280,-655),(680,-632),(300,-667)]
        for i,(x,n) in enumerate(scenery):
            for j in range(3):
                dx,dn = rng.uniform(-55,55),rng.uniform(-47,47)
                width = rng.uniform(27,66)
                self.piece("Scatter_%02d_%d" % (i,j), "Cube", (x+dx,n+dn,width*0.24),
                           (width,width*0.8,width*0.68), "Rocha" if j!=1 else "TorrePedra",
                           yaw=rng.uniform(-90,90), roll=rng.uniform(-20,20))
            for j in range(3):
                self.piece("Brush_%02d_%d" % (i,j), "Cone", (x+48+j*12,n-56+j*12,11),
                           (23,24,25+j*8), "Grama", roll=j*19-19)
        for i,(x,n) in enumerate(((-702,817),(-1112,828),(1778,626),(1814,654))):
            self.piece("Crate_%d" % i, "Cube", (x,n,23), (50,45,46), "Madeira", yaw=i*14)
            self.piece("CrateLid_%d" % i, "Cube", (x,n,48), (53,48,7), "Pista", yaw=i*14)

    def pedestals(self):
        for index,(x,n) in enumerate(PADS,1):
            label = "Pedestal_%02d" % index
            location = vector(x,n,40)
            if index <= 2:
                ped = self.originals[index-1]
                if ped.get_actor_location() != location:
                    move(ped, location)
                visual = self.original_visuals[index-1]
            else:
                ped = self.actor(label, self.pedestal_class, location, rotation())
                visual = self.actor(label + "_Visual", ue.StaticMeshActor, location, rotation())
            self.check_box(ped)
            require(visual.get_attach_parent_actor() in (None,ped), "Unexpected visual parent for " + label)
            comp = visual.get_component_by_class(ue.StaticMeshComponent)
            mesh, materials, scale, profile = self.template
            if index > 2:
                comp.set_static_mesh(mesh)
                visual.set_actor_scale3d(ue.Vector(*scale))
                for slot, material in enumerate(materials):
                    comp.set_material(slot, material)
                comp.set_collision_profile_name(profile, False)
            if visual.get_attach_parent_actor() is None:
                comp.set_editor_property("mobility", self.check_box(ped).get_editor_property("mobility"))
                if visual.get_actor_location() != location:
                    move(visual, location)
                keep = ue.AttachmentRule.KEEP_WORLD
                visual.attach_to_actor(ped, "", keep, keep, keep, False)
                require(visual.get_attach_parent_actor() == ped, "Cannot attach " + label)
            require(self.visual_signature(visual) == self.template, "Visual settings differ for " + label)
            self.piece("PadBase_%02d" % index, "Cylinder", (x,n,27), (207,207,53), "Rocha")
            self.piece("PadCollar_%02d" % index, "Cylinder", (x,n,68), (202,202,27), "TorrePedra")
            self.piece("PadInset_%02d" % index, "Cylinder", (x,n,82), (151,151,5), "Pista")
            for j,yaw in enumerate((0,90)):
                self.piece("PadMark_%02d_%d" % (index,j), "Cube", (x,n,85),
                           (74,15,3), "DetalheAzul", yaw=yaw)
            print("ARENA01 PEDESTAL %s %.0f %.0f 40" % (label,x,-n))

    def frame(self):
        self.camera.set_actor_rotation(rotation(90, pitch=-57), True)
        for distance in range(4800, 7001, 100):
            angle = math.radians(57)
            move(self.camera, ue.Vector(0, distance*math.cos(angle), distance*math.sin(angle)-70))
            extent = framing(self.camera, self.created.values())
            if max(extent) < 0.91:
                print("ARENA01 FRAME %s at %s" % (extent, self.camera.get_actor_location()))
                return
        raise RuntimeError("Arena does not fit in camera")


def framing(camera, actors):
    origin = camera.get_actor_location()
    forward, right, up = (camera.get_actor_forward_vector(), camera.get_actor_right_vector(),
                          camera.get_actor_up_vector())
    tan_half = math.tan(math.radians(35))
    extent_x = extent_y = 0
    for actor in actors:
        if actor.get_actor_label() == "Arena01_Sea":
            continue
        center, box = actor.get_actor_bounds(False)
        for x in (-box.x, box.x):
            for y in (-box.y, box.y):
                for z in (-box.z, box.z):
                    relative = ue.Vector(center.x+x-origin.x, center.y+y-origin.y, center.z+z-origin.z)
                    depth = relative.dot(forward)
                    require(depth > 0, "Geometry behind camera")
                    extent_x = max(extent_x, abs(relative.dot(right)) / (depth*tan_half))
                    extent_y = max(extent_y, abs(relative.dot(up)) / (depth*tan_half) * 16/9)
    return round(extent_x, 3), round(extent_y, 3)


def validate():
    world = level.get_editor_world()
    actors = level.get_all_level_actors()
    ped_class = assets.load_blueprint_class(BLUEPRINT)
    pads = [a for a in actors if a.get_class() == ped_class]
    require(len(pads) == 5, "Expected exactly five pedestals")
    by_label = {a.get_actor_label(): a for a in actors}
    camera = by_label["ArenaCamera"]
    trace = ue.TraceTypeQuery.cast(2)
    require(trace.name == "ECC_BUILD_INTERACT", "Wrong BuildInteract trace index")
    boxes = [Arena.check_box(ped) for ped in pads]
    for a in actors:
        for component in a.get_components_by_class(ue.PrimitiveComponent):
            require(component.get_collision_response_to_channel(COLLISION).value == (2 if component in boxes else 0),
                    "Incorrect BuildInteract response: " + a.get_actor_label())
    for ped, box in zip(pads,boxes):
        label = ped.get_actor_label()
        visual = by_label[label + "_Visual"]
        require(visual.get_attach_parent_actor() == ped, "Lost visual attachment: " + label)
        require(Arena.visual_signature(visual) == Arena.visual_signature(by_label["Pedestal_01_Visual"]),
                "Visual differs: " + label)
        hit = ue.SystemLibrary.line_trace_single(world, camera.get_actor_location(), ped.get_actor_location(),
                                                trace, False, [], ue.DrawDebugTrace.NONE, False)
        require(hit is not None and hit.to_tuple()[10] == box, "BuildInteract trace missed " + label)
    for point in (vector(-1470,10,-40), vector(100,-760,-40), vector(1610,820,70), vector(2600,100,-460)):
        hit = ue.SystemLibrary.line_trace_single(world, camera.get_actor_location(), point,
                                                trace, False, [], ue.DrawDebugTrace.NONE, False)
        require(hit is None, "Environment blocked BuildInteract")
    generated = [a for a in actors if a.actor_has_tag(TAG)]
    require(len({a.get_actor_label() for a in actors}) == len(actors), "Duplicate labels")
    require(camera.get_auto_activate_player_index() == 0
            and camera.get_editor_property("camera_component").get_editor_property("field_of_view") == 70,
            "Wrong camera settings")
    frame = framing(camera, generated)
    require(max(frame) < 0.91, "Arena is outside framing margin")
    print("ARENA01 VALIDATED generated=%d total=%d framing=%s" % (len(generated),len(actors),frame))


def build(save=True):
    rng.seed(412701)
    arena = Arena()
    arena.materials = {key: build_material(key) for key in PALETTE}
    with ue.ScopedEditorTransaction("Build Arena01 landscape"):
        arena.terrain()
        arena.road()
        arena.bridge()
        arena.buildings()
        arena.decoration()
        arena.pedestals()
        floor = arena.actors["ArenaFloor"]
        if floor.get_actor_location().z != -560:
            move(floor, vector(0,0,-560))
        floor.set_actor_enable_collision(False)
        floor.set_actor_hidden_in_game(True)
        arena.frame()
        level.clear_actor_selection_set()
        validate()
        obsolete = [a.get_actor_label() for a in level.get_all_level_actors()
                    if a.actor_has_tag(TAG) and a.get_actor_label() not in arena.created]
        require(not obsolete, "Unexpected old generated actors: " + ", ".join(obsolete))
    if not save:
        return
    require(level.save_current_level(), "Arena save failed")
    require(level.load_level(MAP), "Arena reload failed")
    validate()
    print("ARENA01 SAVED_AND_REOPENED")


if __name__ == "__main__":
    build()

