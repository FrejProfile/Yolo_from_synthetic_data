# You can decrease ghosting frames by choosing "renderer": "PathTracing"  instead of Raytracing
# To do: support arg parse and setup shell launch script





# Initial imports the rest is lazely loaded
import os
import asyncio
import importlib
from pathlib import Path
from typing import Any, Dict, Optional
import traceback
import argparse
import random


"""
parser = argparse.ArgumentParser("Dataset generator")
parser.add_argument("--usd", required=True)
parser.add_argument("--headless", type=bool, default=False, help="Launch script headless, default is False")
parser.add_argument("--height", type=int, default=544, help="Height of image")
parser.add_argument("--width", type=int, default=960, help="Width of image")
parser.add_argument("--num_frames", type=int, default=200, help="Number of frames to record")
parser.add_argument("--distractors", type=str, default="warehouse", 
                    help="Options are 'warehouse' (default), 'additional' or None")
parser.add_argument("--data_dir", type=str, default=os.getcwd() + "/Generated_Data", 
                    help="Location where data will be output")

args, unknown_args = parser.parse_known_args()

# This is the config used to launch simulation. 
CONFIG = {"renderer": "RayTracedLighting", "headless": args.headless, 
          "width": args.width, "height": args.height, "num_frames": args.num_frames}

simulation_app = SimulationApp(launch_config=CONFIG)
"""

# Defines :

# Distractor objects that can be added to the scene
DISTRACTORS_WAREHOUSE =  ["/Isaac/Environments/Simple_Warehouse/Props/S_TrafficCone.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/S_WetFloorSign.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BarelPlastic_A_01.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BarelPlastic_A_02.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BarelPlastic_A_03.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BarelPlastic_B_01.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BarelPlastic_B_01.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BarelPlastic_B_03.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BarelPlastic_C_02.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BottlePlasticA_02.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BottlePlasticB_01.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BottlePlasticA_02.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BottlePlasticA_02.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BottlePlasticD_01.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BottlePlasticE_01.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_BucketPlastic_B.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CardBoxB_01_1262.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CardBoxB_01_1268.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CardBoxB_01_1482.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CardBoxB_01_1683.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CardBoxB_01_291.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CardBoxD_01_1454.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CardBoxD_01_1513.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CratePlastic_A_04.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CratePlastic_B_03.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CratePlastic_B_05.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CratePlastic_C_02.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_CratePlastic_E_02.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_PushcartA_02.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_RackPile_04.usd",
                            "/Isaac/Environments/Simple_Warehouse/Props/SM_RackPile_03.usd"]


## Additional distractors which can be added to the scene
DISTRACTORS_ADDITIONAL = ["/Isaac/Environments/Hospital/Props/Pharmacy_Low.usd",
                        "/Isaac/Environments/Hospital/Props/SM_BedSideTable_01b.usd",
                        "/Isaac/Environments/Hospital/Props/SM_BooksSet_26.usd",
                        "/Isaac/Environments/Hospital/Props/SM_BottleB.usd",
                        "/Isaac/Environments/Hospital/Props/SM_BottleA.usd",
                        "/Isaac/Environments/Hospital/Props/SM_BottleC.usd",
                        "/Isaac/Environments/Hospital/Props/SM_Cart_01a.usd",
                        "/Isaac/Environments/Hospital/Props/SM_Chair_02a.usd",
                        "/Isaac/Environments/Hospital/Props/SM_Chair_01a.usd",
                        "/Isaac/Environments/Hospital/Props/SM_Computer_02b.usd",
                        "/Isaac/Environments/Hospital/Props/SM_Desk_04a.usd",
                        "/Isaac/Environments/Hospital/Props/SM_DisposalStand_02.usd",
                        "/Isaac/Environments/Hospital/Props/SM_FirstAidKit_01a.usd",
                        "/Isaac/Environments/Hospital/Props/SM_GasCart_01c.usd",
                        "/Isaac/Environments/Hospital/Props/SM_Gurney_01b.usd",
                        "/Isaac/Environments/Hospital/Props/SM_HospitalBed_01b.usd",
                        "/Isaac/Environments/Hospital/Props/SM_MedicalBag_01a.usd",
                        "/Isaac/Environments/Hospital/Props/SM_Mirror.usd",
                        "/Isaac/Environments/Hospital/Props/SM_MopSet_01b.usd",
                        "/Isaac/Environments/Hospital/Props/SM_SideTable_02a.usd",
                        "/Isaac/Environments/Hospital/Props/SM_SupplyCabinet_01c.usd",
                        "/Isaac/Environments/Hospital/Props/SM_SupplyCart_01e.usd",
                        "/Isaac/Environments/Hospital/Props/SM_TrashCan.usd",
                        "/Isaac/Environments/Hospital/Props/SM_Washbasin.usd",
                        "/Isaac/Environments/Hospital/Props/SM_WheelChair_01a.usd",
                        "/Isaac/Environments/Office/Props/SM_WaterCooler.usd",
                        "/Isaac/Environments/Office/Props/SM_TV.usd",
                        "/Isaac/Environments/Office/Props/SM_TableC.usd",
                        "/Isaac/Environments/Office/Props/SM_Recliner.usd",
                        "/Isaac/Environments/Office/Props/SM_Personenleitsystem_Red1m.usd",
                        "/Isaac/Environments/Office/Props/SM_Lamp02_162.usd",
                        "/Isaac/Environments/Office/Props/SM_Lamp02.usd",
                        "/Isaac/Environments/Office/Props/SM_HandDryer.usd",
                        "/Isaac/Environments/Office/Props/SM_Extinguisher.usd"]


TEXTURES = ["/Isaac/Materials/Textures/Patterns/nv_asphalt_yellow_weathered.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_tile_hexagonal_green_white.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_rubber_woven_charcoal.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_granite_tile.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_tile_square_green.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_marble.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_brick_reclaimed.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_concrete_aged_with_lines.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_wooden_wall.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_stone_painted_grey.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_wood_shingles_brown.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_tile_hexagonal_various.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_carpet_abstract_pattern.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_wood_siding_weathered_green.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_animalfur_pattern_greys.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_artificialgrass_green.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_bamboo_desktop.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_brick_reclaimed.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_brick_red_stacked.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_fireplace_wall.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_fabric_square_grid.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_granite_tile.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_marble.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_gravel_grey_leaves.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_plastic_blue.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_stone_red_hatch.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_stucco_red_painted.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_rubber_woven_charcoal.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_stucco_smooth_blue.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_wood_shingles_brown.jpg",
            "/Isaac/Materials/Textures/Patterns/nv_wooden_wall.jpg"]



config = {
    
    "launch_config" : {
        "renderer" : "RaytracedLighting",
        "headless" : False
    },
    
    "env_url": "/Isaac/Environments/Simple_Warehouse/warehouse.usd",
    "resolution": [512, 512],
    "rt_subframes": 4,
    "writer": "BasicWriter",
    "writer_config": {
        "output_dir": "/home/user/Desktop/Learning/Isaac_tutorials/Yolo_chair/Generated_Data",
        "rgb": True,
        "bounding_box_2d_tight": True,
        "semantic_segmentation": True,
        "distance_to_image_plane": True,
        "bounding_box_3d": True,
        "occlusion": True,
    },
    "clear_previous_semantics" : True,
    "out_dir" : "/home/user/Desktop/Learning/Isaac_tutorials/Yolo_chair/Generated_Data",
    "num_frames": 20,
    "close_app_after_run": True,
    "usd": "/home/user/Desktop/Learning/Isaac_tutorials/Yolo_chair/custom_usd/taburat.usd"
    
}


# functions
def build_parser():
    p = argparse.ArgumentParser("Dataset generator", add_help=True)

    # top-level
    p.add_argument("--env_url", default=None)
    p.add_argument("--usd", default=None)
    p.add_argument("--out_dir", default=None)
    p.add_argument("--num_frames", type=int, default=None)
    p.add_argument("--rt_subframes", type=int, default=None)
    p.add_argument("--close_app_after_run", type=int, choices=[0,1], default=None)

    # launch_config
    p.add_argument("--renderer", default=None)
    p.add_argument("--headless", type=int, choices=[0,1], default=None)

    # resolution
    p.add_argument("--width", type=int, default=None)
    p.add_argument("--height", type=int, default=None)

    # writer
    p.add_argument("--writer", default=None)
    p.add_argument("--writer_output_dir", default=None)

    # writer_config toggles (0/1 so we can detect “passed” cleanly)
    p.add_argument("--rgb", type=int, choices=[0,1], default=None)
    p.add_argument("--bounding_box_2d_tight", type=int, choices=[0,1], default=None)
    p.add_argument("--semantic_segmentation", type=int, choices=[0,1], default=None)
    p.add_argument("--distance_to_image_plane", type=int, choices=[0,1], default=None)
    p.add_argument("--bounding_box_3d", type=int, choices=[0,1], default=None)
    p.add_argument("--occlusion", type=int, choices=[0,1], default=None)

    return p


def kit_is_running() -> bool:
    try:
        import omni.kit.app
        return omni.kit.app.get_app() is not None
    except Exception:
        return False

# Classes

class IsaacModuleProvider:
    """
    Description:
    -   Class acts as an provider/base class for any other clases that needs to use isaac sims modules
    
    Example: 
    -   Its used by MovePrimsMixin, SemanticsMixin, SDGGenerator
    
    """
    
    
    def __init__(self):
        self._modules = None

    def m(self):
        if self._modules is None:
            self._modules = self._lazy_imports()
        return self._modules

    def _lazy_imports(self):
        """
        Imports needed modules related to isaac sim.
        Should be called after simulation_app has been created or it will cause import errors
        
            Returns:
                Dictionary with all the imported modules so they can be used simillar to: 
                from "module" import "submodule" as "prefered_name"
        
        
        """
        if self._modules is not None:
            return self._modules

        rep = importlib.import_module("omni.replicator.core")
        omni_usd = importlib.import_module("omni.usd")
        omni_client = importlib.import_module("omni.client")
        kit_app = importlib.import_module("omni.kit.app")
        
        from isaacsim.core.utils import prims
        from isaacsim.core.utils.rotations import euler_angles_to_quat
        from isaacsim.core.utils.stage import get_current_stage, open_stage
        from isaacsim.storage.native import get_assets_root_path
        from pxr import Gf, Semantics, Usd, UsdGeom, Vt, Sdf
        from isaacsim.core.utils.semantics import remove_labels, add_labels, get_semantics, add_update_semantics
        from semantics.schema.editor import remove_prim_semantics
        carb = importlib.import_module("carb")
        
        self._modules = {
            "rep": rep,
            "omni_usd": omni_usd,
            "kit_app": kit_app,
            "omni_client": omni_client,
            "prims": prims,
            "euler_angles_to_quat": euler_angles_to_quat,
            "get_current_stage": get_current_stage,
            "open_stage": open_stage,
            "get_assets_root_path": get_assets_root_path,
            "remove_labels": remove_labels,
            "add_labels": add_labels,
            "get_semantics": get_semantics,
            "add_update_semantics": add_update_semantics,
            "remove_prim_semantics": remove_prim_semantics,
            "UsdGeom": UsdGeom,
            "Gf": Gf,
            "Semantics": Semantics,
            "Usd": Usd,
            "Vt": Vt,
            "Sdf": Sdf,
            "carb": carb,
        }
        return self._modules


class MovePrimsMixin:
    """
    Description:
        Shuffle prims and corrects offsets.
        This is a class that relies on mixing, and that the object its inherited under has access to self.m
    """
    def m(self):
        raise NotImplementedError("MovePrimsMixin requires host class to provide m()")
    
    def move_prim_random(self, prim_path, pos, rot):
        
        m = self.m()
        get_current_stage, UsdGeom, Gf = m["get_current_stage"], m["UsdGeom"], m["Gf"]
        
        #stage = omni.usd.get_context().get_stage()
        stage = get_current_stage()
        prim  = stage.GetPrimAtPath(prim_path)
        xform = UsdGeom.Xformable(prim)
        
        # write local translate 
        ops = xform.GetOrderedXformOps()
        t_op = next((op for op in ops if op.GetOpType()==UsdGeom.XformOp.TypeTranslate), None)
        if t_op is None:
            t_op = xform.AddTranslateOp(precision=UsdGeom.XformOp.PrecisionDouble)
        t_op.Set(Gf.Vec3f(pos[0], pos[1], pos[2]))
        
        rot_op = next((op for op in xform.GetOrderedXformOps()
                    if op.GetOpType()==UsdGeom.XformOp.TypeRotateXYZ), None)
        if rot_op is None:
            rot_op = xform.AddRotateXYZOp(precision=UsdGeom.XformOp.PrecisionFloat)
        rot_op.Set(Gf.Vec3f(rot[0], rot[1], rot[2]))
        
    def corect_offset(self, prim_path):
        m = self.m()
        get_current_stage, UsdGeom, Usd = m["get_current_stage"], m["UsdGeom"], m["Usd"]
        
        stage = get_current_stage()
        #stage = omni.usd.get_context().get_stage()
        prim  = stage.GetPrimAtPath(prim_path)

        # New cache each call; disable extentsHint to avoid stale authored extents
        bbox_cache = UsdGeom.BBoxCache(
            Usd.TimeCode.Default(),
            includedPurposes=[UsdGeom.Tokens.default_, UsdGeom.Tokens.render],
            useExtentsHint=False,  # <— key change
        )
        aabb = bbox_cache.ComputeWorldBound(prim).ComputeAlignedBox()
        min_z = aabb.GetMin()[2]
        if min_z < 0.0:
            self._add_world_offset(prim_path, dz=-min_z)

    def _add_world_offset(self, prim_path, dx=0.0, dy=0.0, dz=0.0 ):
        
        m = self.m()
        Usd, UsdGeom, get_current_stage, Gf  = m["Usd"], m["UsdGeom"], m["get_current_stage"], m["Gf"]   
        
        time = Usd.TimeCode.Default()
        stage = get_current_stage()
        #stage = omni.usd.get_context().get_stage()
        prim  = stage.GetPrimAtPath(prim_path)
        if not prim.IsValid():
            raise ValueError(f"Prim not found: {prim_path}")

        # parent world transform
        parent = prim.GetParent()
        parent_M = UsdGeom.Xformable(parent).ComputeLocalToWorldTransform(time) if (parent and parent.IsValid()) else Gf.Matrix4d(1)

        # world → parent/local delta
        local_delta = parent_M.GetInverse().TransformDir(Gf.Vec3d(dx, dy, dz))

        xform = UsdGeom.Xformable(prim)

        # find or create a translate op
        translate_op = next((op for op in xform.GetOrderedXformOps()
                            if op.GetOpType() == UsdGeom.XformOp.TypeTranslate), None)
        if translate_op is None:
            translate_op = xform.AddTranslateOp(precision=UsdGeom.XformOp.PrecisionDouble)

        cur = translate_op.Get(time) or Gf.Vec3d(0.0, 0.0, 0.0)
        new_t = Gf.Vec3d(cur[0] + local_delta[0], cur[1] + local_delta[1], cur[2] + local_delta[2])
        translate_op.Set(new_t, time)

     

######################################################################################
class SetSemanticsMixin:
    """
    Description:
        Removes and sets semantic keywords.
        This is a class that relies on mixing, and that the object its inherited under has access to self.m
    """
    def m(self):
        raise NotImplementedError("SetSemanticsMixin requires host class to provide m()")
    
    def remove_semantics_all(self, stage = None):
        
        m = self.m()
        
        get_current_stage, Semantics, remove_labels = m["get_current_stage"], m["Semantics"], m["remove_labels"]
                
        if stage == None:
            stage = get_current_stage()
        
        for prim in stage.Traverse():
            if prim.HasAPI(Semantics.SemanticsAPI):
                processed_instances = set()
                for property in prim.GetProperties():
                    is_semantic = Semantics.SemanticsAPI.IsSemanticsAPIPath(property.GetPath())
                    if is_semantic:
                        instance_name = property.SplitName()[1]
                        
                        processed_instances.add(instance_name)
                        sem = Semantics.SemanticsAPI.Get(prim, instance_name)
                        type_attr = sem.GetSemanticTypeAttr()
                        data_attr = sem.GetSemanticDataAttr()
                        
                        # remove semantics of all other prims
                        prim.RemoveProperty(type_attr.GetName())
                        prim.RemoveProperty(data_attr.GetName())
                        prim.RemoveAPI(Semantics.SemanticsAPI, instance_name)
        
            remove_labels(prim)
            prim.RemoveProperty("semantics:labels:class")
            prim.RemoveProperty("semantics:class")
    


    def set_labels(self):
        
        m = self.m()

        get_current_stage, add_labels, Usd = m["get_current_stage"], m["add_labels"], m["Usd"]
        
        stage = get_current_stage()
        mesh_paths = self._get_meshes()
        semantic_data = self._get_labels()
        
        #tracked paths used by camera
        tracked_prims = []
        
        for i in range(len(semantic_data)):
            for mesh in mesh_paths:
                if str(semantic_data[i][0] +"/") in mesh:
                    print("yes")
                    print("mesh_path: ", mesh)
                    print("label: ", semantic_data[i][1])
                    print("\n")
                    with Usd.EditContext(stage, stage.GetRootLayer()):
                        stage.OverridePrim(mesh)
                        prim = stage.GetPrimAtPath(mesh)
                        #add_labels(prim, labels = ["name"])
                        self._ensure_tokenarray_attr(prim)
                        add_labels(prim, labels = semantic_data[i][1], instance_name="class")
                        
                        tracked_prims.append(str(prim.GetPath()))
                        
        return tracked_prims
    
    def _ensure_tokenarray_attr( self, prim):
        """Make sure attr exists with type token[]; fix bad specs if needed."""
        
        m = self.m()
        Sdf = m["Sdf"]
        
        attr = prim.GetAttribute("semantics:labels:class")
        if not attr or attr.GetTypeName() != Sdf.ValueTypeNames.TokenArray:
            if not attr or attr.GetTypeName() != Sdf.ValueTypeNames.TokenArray:
                # Block any bad/old spec in the current layer, then recreate with the right type.
                if prim.HasAttribute("semantics:labels:class"):
                    prim.RemoveProperty("semantics:labels:class")
                attr = prim.CreateAttribute("semantics:labels:class", Sdf.ValueTypeNames.TokenArray)

        return attr 
    
    def _get_meshes(self):
        m = self.m()
        get_current_stage = m["get_current_stage"]
        
        stage = get_current_stage()
        ROOT_PATH = "/Replicator"   # subtree to travers
        root = stage.GetPrimAtPath(ROOT_PATH) if ROOT_PATH else stage.GetDefaultPrim()

        all_meshes = []
        for prim in stage.Traverse():
            if not prim.IsActive():
                continue
            if not prim.GetPath().HasPrefix(root.GetPath()):
                continue
            if prim.GetTypeName() == "Mesh":
                all_meshes.append(str(prim.GetPath()))
        
        return all_meshes
    
    def _get_labels(self):
        m = self.m()
        
        get_current_stage = m["get_current_stage"]
        stage = get_current_stage()
        ROOT_PATH = "/Replicator"   # subtree to travers
        root = stage.GetPrimAtPath(ROOT_PATH) if ROOT_PATH else stage.GetDefaultPrim()

        #list of semantics labels and where they are located
        semantic_data = []
        for prim in stage.Traverse():
            if not prim.IsActive():
                continue
            if not prim.GetPath().HasPrefix(root.GetPath()):
                continue
            else:
                if prim.GetCustomDataByKey("spawnLabel"):
                    semantic_data.append((str(prim.GetPath()), prim.GetCustomDataByKey("spawnLabel")))             
        return   semantic_data 
    
###################################################################

class SDGGenerator(IsaacModuleProvider, MovePrimsMixin, SetSemanticsMixin): # the order is important IsaacModuleProvider has to be inherited first
    """
    Docstring for SDGGenerator
    
    :var Returns: Description
    """
    def __init__(self, config: dict, resolution=(640, 480)):
        
        # Call the module loader constructor
        IsaacModuleProvider.__init__(self)
        
        
        self.launch_config = dict(config["launch_config"])
        self.out_dir = Path(config["out_dir"])
        self.resolution = config["resolution"]
        self.config = config

        self._simulation_app = None
        self._owns_app = False

        # Keep replicator objects alive
        self._centered_cameras = []
        self._tracking_cameras = []
        self._rp = []
        self._writer = None
        self._writer_viz = None
        
        self._tracked_prim_paths = []
        self._kit_app = None

        # UI async task (so we can cancel on close/re-run)
        self._task: Optional[asyncio.Task] = None

        # Ensure Kit (standalone) or reuse Kit (UI)
        self._ensure_app()
        self._warmup_if_standalone()

        # Safe to import omni/rep now
        self._modules = self.m()
        self.out_dir.mkdir(parents=True, exist_ok=True)

    # ---------- lifecycle ----------
    def close(self):
        # Stop async loop if running (UI mode)
        if self._task is not None and not self._task.done():
            self._task.cancel()
        self._task = None

        # Detach writer before destroying render product
        if self._writer is not None:
            try:
                self._writer.detach()
            except Exception:
                pass
            self._writer = None
        
        if self._writer_viz is not None:
            try:
                self._writer_viz .detach()
            except Exception:
                pass
            self._writer_viz  = None

        for rp in self._rp:
            try:
                rp.destroy()
            except Exception:
                pass
        self._rp = []

        for camera in self._tracking_cameras:
            try:
                camera.destroy()
            except Exception:
                pass
        self._tracking_cameras = []
        
        for camera in self._centered_cameras:
            try:
                camera.destroy()
            except Exception:
                pass  
        self._centered_cameras = []

        # Close SimulationApp only if we created it
        if self._owns_app and self._simulation_app is not None:
            try:
                self._simulation_app.close()
            except Exception:
                pass
            self._simulation_app = None
            self._owns_app = False

    # ---------- setup ----------
    def setup(self):
        m = self.m()
        get_current_stage, carb, rep = m["get_current_stage"], m["carb"], m["rep"]
        self._loading_stage()
        
        #improve image quality
        carb.settings.get_settings().set("rtx/post/dlss/execMode", 2)
        rep.orchestrator.set_capture_on_play(False)
        # adding object to the scene
        distractors = self._add_distractors(distractor_type="warehouse")
        self._tracked_prim_paths = self._add_tracked_objects( 2, container_path = "/Replicator/tracked_items", label = "taburat")
        self.remove_semantics_all()
        self.set_labels()   
        print("tracked prims: " + str(self._tracked_prim_paths))
        
        # adding cameras and rendering products
        self.resolution = [1920, 1080]
        centered_camera_amount = 2
        
        for i in range(centered_camera_amount):
            self._centered_cameras.append(rep.create.camera( focus_distance=400.0, focal_length=24.0, clipping_range=(0.1, 10000000.0), name="Centered_camera"))
            self._rp.append(rep.create.render_product(self._centered_cameras[i], self.resolution, name="Centered_render"))
        

        for i in range(len(self._tracked_prim_paths)):
            self._tracking_cameras.append(rep.create.camera( focus_distance=400.0, focal_length=24.0, clipping_range=(0.1, 10000000.0), name="Tracking_camera"))
            self._rp.append(rep.create.render_product(self._tracking_cameras[i], self.resolution, name="Tracking_render"))
        

        # Disable the render products until SDG to improve perf by avoiding unnecessary rendering
        for rp in self._rp:
            rp.hydra_texture.set_updates_enabled(True)
            
        #writer
        self._writer = rep.writers.get(self.config["writer"])
        self._writer.initialize(output_dir=self.config["out_dir"], rgb=True, bounding_box_2d_tight=True)
        self._writer.attach(self._rp)
        
        self._writer_viz = rep.WriterRegistry.get("DataVisualizationWriter")
        self._writer_viz.initialize(output_dir="/home/user/Desktop/Isaac_tutorials/Yolo_chair/visualization", bounding_box_2d_tight=True, bounding_box_2d_loose=False, 
                            bounding_box_2d_tight_params={
                                "background": "rgb",     # or "normals"
                                "outline": "green",      # or [R, G, B] 0..255 depending on build
                                "fill": None             # None -> no fill
                                })
        self._writer_viz.attach(self._rp) 
        
        textures = self._full_textures_list()  
        
        with rep.trigger.on_custom_event(event_name= "randomize_texture_color"):
            random_mat_floor = rep.create.material_omnipbr(diffuse_texture=rep.distribution.choice(textures),
                                                        roughness=rep.distribution.uniform(0, 1),
                                                        metallic=rep.distribution.choice([0, 1]),
                                                        emissive_texture=rep.distribution.choice(textures),
                                                        emissive_intensity=rep.distribution.uniform(0, 1000),)
            # select random wall material
            random_mat_wall = rep.create.material_omnipbr(diffuse_texture=rep.distribution.choice(textures),
                                                        roughness=rep.distribution.uniform(0, 1),
                                                        metallic=rep.distribution.choice([0, 1]),
                                                        emissive_texture=rep.distribution.choice(textures),
                                                        emissive_intensity=rep.distribution.uniform(0, 1000),)
            
            with rep.get.prims(path_pattern="SM_Floor"):
                rep.randomizer.materials(random_mat_floor)

            with rep.get.prims(path_pattern="SM_Wall"):
                rep.randomizer.materials(random_mat_wall)
            
            with rep.get.prims(semantics=[("class", "taburat")]):
                rep.randomizer.color(colors=rep.distribution.uniform((0, 0, 0), (1, 1, 1)))
                
                
                
        with rep.trigger.on_custom_event(event_name= "shuffle_distractors"):
                
            with distractors:
                rep.modify.pose(position=rep.distribution.uniform((-6, -6, 0), (6, 12, 0)),
                                                rotation=rep.distribution.uniform((0, 0, 0), (0, 0, 360)),
                                                scale=rep.distribution.uniform(1, 1.5))
            
            
        with rep.trigger.on_custom_event(event_name= "move_cameras"):
            
            for i in range(len(self._tracking_cameras)):
                with self._tracking_cameras[i]:
                    rep.modify.pose(rep.distribution.uniform((-6, -6, 0.4), (6, 6, 5)),
                                look_at = self._tracked_prim_paths[i])
                    
            for cam in self._centered_cameras:
                with cam:
                    rep.modify.pose(
                        position=rep.distribution.uniform((-9.2, -11.8, 0.4), (7.2, 15.8, 4)),
                        look_at=(0, 0, 0)
                )

        
        with rep.trigger.on_custom_event(event_name= "modify_light"):
            with rep.get.prims(path_pattern="RectLight"):
                    rep.modify.attribute("color", rep.distribution.uniform((0, 0, 0), (1, 1, 1)))
                    rep.modify.attribute("intensity", rep.distribution.normal(100000.0, 600000.0))
                    rep.modify.visibility(rep.distribution.choice([True, False, False, False, False, False, False])) 
           
    # ---------- running ----------
    
    def _frame_pre(self, i: int):
        """Everything you do per-frame BEFORE the capture step (shared)."""
        m = self.m()
        rep = m["rep"]

        print(f"Step {i}\n")

        # --- your tracked object shuffle ---
        if i % 2 == 0:
            for prim_path in self._tracked_prim_paths:
                pos = [random.uniform(-6, 6), random.uniform(-6, 12), 0.0]
                rot = [random.uniform(0, 360), random.uniform(0, 360), random.uniform(0, 360)]
                self.move_prim_random(prim_path, pos, rot)
                self.corect_offset(prim_path)
        else:
            for prim_path in self._tracked_prim_paths:
                pos = [random.uniform(-6, 6), random.uniform(-6, 12), 0.0]
                rot = [0.0, 0.0, random.uniform(0, 360)]
                self.move_prim_random(prim_path, pos, rot)
                self.corect_offset(prim_path)

        # --- optional: stop viz writer after frame 10 ---
        if i == 10 and getattr(self, "_writer_viz", None) is not None:
            try:
                self._writer_viz.detach()
            except Exception:
                pass
            self._writer_viz = None

        # --- trigger replicator graphs defined in setup() ---
        rep.utils.send_og_event("move_cameras")
        rep.utils.send_og_event("shuffle_distractors")
        rep.utils.send_og_event("randomize_texture_color")
        rep.utils.send_og_event("modify_light")
    
    
    def run(self, frames: int = None, rt_subframes: int = 4):
        """Auto-pick: UI -> async task, Standalone -> sync loop."""
        if frames is None:
            frames = self.config["num_frames"]

        if kit_is_running():          # Isaac Sim UI already open
            return self.run_ui(frames, rt_subframes)
        else:                         # standalone/headless (you own SimulationApp)
            return self.run_standalone(frames, rt_subframes)

    def run_ui(self, frames: int, rt_subframes: int):
        """Non-blocking in UI/VSCode: schedules an async task."""
        # schedule async task (don’t block UI)
        if self._task is not None and not self._task.done():
            print("[ui] already running")
            return
        self._task = asyncio.ensure_future(self._run_async(frames, rt_subframes))

    async def _run_async(self, frames: int, rt_subframes: int):
        rep = self.m()["rep"]
        for i in range(frames):
            self._frame_pre(i)  # <-- your shuffle + OG events, defined once
            await rep.orchestrator.step_async(rt_subframes=rt_subframes)

            # optional but recommended to keep UI responsive:
            await self._kit_app.next_update_async()


    def run_standalone(self, frames: int, rt_subframes: int):
        rep = self.m()["rep"]
        for i in range(frames):
            self._frame_pre(i)
            rep.orchestrator.step(rt_subframes=rt_subframes)

            # optional but often helpful in standalone:
            if self._simulation_app is not None:
                self._simulation_app.update()

        rep.orchestrator.wait_until_complete()

    # ---------- internals ----------
    def _ensure_app(self):
        if kit_is_running():
            import omni.kit.app
            self._kit_app = omni.kit.app.get_app()   # <-- THIS is the UI app
            self._simulation_app = None
            self._owns_app = False
            return

        from omni.isaac.kit import SimulationApp
        self._simulation_app = SimulationApp(self.launch_config)
        self._owns_app = True
        self._kit_app = None
        
    def _loading_stage(self):
        """
        Description:
        -   Loads external scene via nucleus.
        -   self.config['env_url'] = Path to scene from server
        """
        
        m = self.m()
        carb = m["carb"]
        get_assets_root_path = m["get_assets_root_path"]
        open_stage = m["open_stage"]

        assets_root_path = get_assets_root_path()
        if assets_root_path is None:
            carb.log_error("Could not get nucleus server path, closing application..")

        
        # Open the given environment in a new stage
        print(f"[scene_based_sdg] Loading Stage {self.config['env_url']}")
        if not open_stage(assets_root_path + config["env_url"]):
            print("couldnt load stage")
            carb.log_error(f"Could not open stage{self.config['env_url']}, closing application..")
    
        print(f"[scene_based_sdg] Loaded Stage {self.config['env_url']}")

    def _warmup_if_standalone(self, n: int = 5):
        if self._simulation_app is None:
            return
        for _ in range(n):
            self._simulation_app.update()

    def _full_textures_list(self):
        m = self.m()
        get_assets_root_path = m["get_assets_root_path"]
        assets_root_path = get_assets_root_path()
        full_tex_list = []
        for texture in TEXTURES:
            full_tex_list.append(str(assets_root_path + texture))

        return full_tex_list
    

    def _to_file_url(self ,path: str) -> str:
        """
            
        """
        omni_client = self.m()["omni_client"]
        p = os.path.abspath(path).replace("\\", "/")
        if not p.startswith("file://"):
            p = "file://" + p
        return omni_client.normalize_url(p)

    def _add_distractors(self, distractor_type="warehouse", custom_distractors = None):
        
        """
        Create a groups of distractors from loaded usd objects and adds them to the scene
        """
        
        m = self.m()
        get_assets_root_path = m["get_assets_root_path"]
        rep = m["rep"]
        
        assets_root_path = get_assets_root_path()
        
        if custom_distractors:
            full_distractors = custom_distractors
            
        elif distractor_type == "warehouse":
            full_distractors = DISTRACTORS_WAREHOUSE
            
        elif distractor_type == "additional":
            full_distractors = DISTRACTORS_ADDITIONAL
        
        distractors = [rep.create.from_usd(str(assets_root_path + distractor_path), count=1) for distractor_path in full_distractors]
        distractor_group = rep.create.group(distractors)
        return distractor_group


    def _add_tracked_objects(self, amount, container_path = "/Replicator/tracked_items", label = "", stage = None, batch_id = "track_object"):
        """
        Description:
        -   Adds the objects we want to track seperate to add distractors function. They spwan under:
                /Replicator/tracked_items_"label"
            It then keep a refference to those newly created objects through a list by compairing the prims before and after we added
            the objects to track
            
            It then tags the new created objects with Custom data that we can sort them by strings
            
            The prim created has its path in self.config["usd"] and could be updated to be more versetile later
        
        Params:
            amount: the amount of objects created to track
            container_path: The folder that its gonna spawn the tracked objects in, also the folder it traverses to find any other objects
            label: name of prim and part of searchable custom data under "spawnLabel"
            stage: the stage
            batch_id: searchable custom data under "spawnBatchId"
        """
        # Making sure modules used are imported
        m = self.m()
        get_current_stage = m["get_current_stage"]
        rep = m["rep"]
        UsdGeom = m["UsdGeom"]
        Sdf = m["Sdf"]
        
        # we assing the prim the same name as the label
        name = label
        
        #used to point to the xform to manipulate the object
        tracked_paths = []
        
        if stage == None:
            stage = get_current_stage()
        
        if label:
            name = str("_"  + label)
            
        parent = f"{container_path}{name}"
        UsdGeom.Xform.Define(stage, Sdf.Path(parent))
        
        before = {c.GetPath().pathString for c in stage.GetPrimAtPath(parent).GetChildren()}
        rep.create.from_usd(
            self._to_file_url(self.config["usd"]),
            scale=rep.distribution.uniform((0.1, 0.1, 0.1), (0.1, 0.1, 0.1)),
            count=amount,
            parent=parent,
            )
        
        container = stage.GetPrimAtPath(parent)
        after = {c.GetPath().pathString for c in container.GetChildren()}
        new_children = sorted(after - before)

        for path in new_children:
            prim = stage.GetPrimAtPath(path)
            prim.SetCustomDataByKey("spawnBatchId", batch_id)
            if label:
                prim.SetCustomDataByKey("spawnLabel", label)

            tracked_paths.append(str(prim.GetPath()))

        return tracked_paths
    
    
# ---- UI-friendly global handle (prevents GC + easy rerun cleanup) ----
GEN: Optional[SDGGenerator] = None


def main():
    global GEN

    # If rerunning in UI, clean up previous run first
    if GEN is not None:
        try:
            GEN.close()
        except Exception:
            pass
        GEN = None

    # Takes arguments and parse
    #parser = build_parser()


    GEN = SDGGenerator(config= config)
    GEN.setup()
    GEN.run(frames= 1000)

    # In standalone, the script will exit immediately unless we close.
    # Since run_standalone is blocking and finishes, we close right after.
    if not kit_is_running():
        GEN.close()
        GEN = None



try:
    main()
except Exception as e:
    raise