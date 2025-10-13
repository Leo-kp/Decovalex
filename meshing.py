from pathlib import Path
import gmsh
import math

def create_rectangle_mesh(
    filepath: Path,
    width: float,
    height: float,
    mesh_size: float,
    center_z: float = 0.0
) -> None:

    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", mesh_size)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", mesh_size)
    gmsh.model.add(filepath.stem)

    z = center_z

    p1 = gmsh.model.occ.addPoint(0.0,    z + height/2, 0.0, mesh_size)
    p2 = gmsh.model.occ.addPoint(width,  z + height/2, 0.0, mesh_size)
    p3 = gmsh.model.occ.addPoint(width,  z - height/2, 0.0, mesh_size)
    p4 = gmsh.model.occ.addPoint(0.0,    z - height/2, 0.0, mesh_size)
    gmsh.model.occ.synchronize()

    l1 = gmsh.model.occ.addLine(p2, p1)
    l2 = gmsh.model.occ.addLine(p1, p4)
    l3 = gmsh.model.occ.addLine(p4, p3)
    l4 = gmsh.model.occ.addLine(p3, p2)
    gmsh.model.occ.synchronize()

    cl   = gmsh.model.occ.addCurveLoop([l1, l2, l3, l4])
    surf = gmsh.model.occ.addPlaneSurface([cl])
    gmsh.model.occ.synchronize()

    pg_domain = gmsh.model.addPhysicalGroup(2, [surf])
    gmsh.model.setPhysicalName(2, pg_domain, "domain")
    bcs = [("top", l1), ("left", l2), ("bottom", l3), ("right", l4)]
    for name, line in bcs:
        pg = gmsh.model.addPhysicalGroup(1, [line])
        gmsh.model.setPhysicalName(1, pg, name)

    gmsh.model.mesh.generate(2)
    gmsh.write(str(filepath.with_suffix(".msh")))
    gmsh.finalize()

def create_rectangle_frac_mesh(
    filepath: Path,
    width: float,
    height: float,
    mesh_size: float,
    center_z: float = 0.0,
    mode="domain",
) -> None:

    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", mesh_size)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", mesh_size)
    gmsh.model.add(filepath.stem)
    
    z = center_z
    
    p1 = gmsh.model.occ.addPoint(0.0, z + height / 2, 0.0, mesh_size)
    p2 = gmsh.model.occ.addPoint(width, z + height / 2, 0.0, mesh_size)
    p3 = gmsh.model.occ.addPoint(width, z - height / 2, 0.0, mesh_size)
    p4 = gmsh.model.occ.addPoint(0.0, z - height / 2, 0.0, mesh_size)
    
    angle_rad = math.radians(30.0)
    p5_x = 0.0
    p6_x = width
    p5_y = z - width * math.tan(angle_rad) / 2
    p6_y = z + width * math.tan(angle_rad) / 2
    
    p5 = gmsh.model.occ.addPoint(p5_x, p5_y, 0.0, mesh_size)
    p6 = gmsh.model.occ.addPoint(p6_x, p6_y, 0.0, mesh_size)
    gmsh.model.occ.synchronize()
    
    l1 = gmsh.model.occ.addLine(p2, p1)
    l2 = gmsh.model.occ.addLine(p1, p5)
    l3 = gmsh.model.occ.addLine(p5, p4)
    l4 = gmsh.model.occ.addLine(p4, p3)
    l5 = gmsh.model.occ.addLine(p3, p6)
    l6 = gmsh.model.occ.addLine(p6, p2)
    l7 = gmsh.model.occ.addLine(p6, p5)
    gmsh.model.occ.synchronize()
    
    cl1 = gmsh.model.occ.addCurveLoop([l1, l2, -l7, l6])
    surf1 = gmsh.model.occ.addPlaneSurface([cl1])
    cl2 = gmsh.model.occ.addCurveLoop([l4, l5, l7, l3])
    surf2 = gmsh.model.occ.addPlaneSurface([cl2])
    gmsh.model.occ.synchronize()
    gmsh.model.mesh.generate(2)

    if mode == "BC":
        bcs = [("top", l1), ("bottom", l4)]
        for name, line in bcs:
            pg = gmsh.model.addPhysicalGroup(1, [line])
            gmsh.model.setPhysicalName(1, pg, name)
        gmsh.model.addPhysicalGroup(1, [l5, l6], name="right")
        gmsh.model.addPhysicalGroup(1, [l2, l3], name="left")
        gmsh.model.addPhysicalGroup(0, [p4], name="p4")
        gmsh.model.addPhysicalGroup(0, [p3], name="p3")
      
    elif mode == "domain":
        gmsh.model.addPhysicalGroup(2, [surf1], name="top_surf")
        gmsh.model.addPhysicalGroup(2, [surf2], name="bot_surf")
        gmsh.model.addPhysicalGroup(1, [l7], name="fracture")
      
    gmsh.write(str(filepath.with_suffix(".msh")))
    gmsh.finalize()

def create_cube_mesh(
    filepath: Path,
    width: float,
    height: float,
    thickness: float,
    mesh_size: float,
    center_z: float = 0.0
) -> None:
    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", mesh_size)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", mesh_size)
    gmsh.model.add(filepath.stem)

    z0 = center_z - thickness/2.0
    z1 = center_z + thickness/2.0

    # 1) Create corner points
    coords = [
        (0.0,     0.0,     z0),  
        (width,   0.0,     z0),  
        (width,   height,  z0),  
        (0.0,     height,  z0),  
        (0.0,     0.0,     z1),  
        (width,   0.0,     z1),  
        (width,   height,  z1),  
        (0.0,     height,  z1)   
    ]
    pts = [gmsh.model.occ.addPoint(x, y, z, mesh_size) for x, y, z in coords]
    gmsh.model.occ.synchronize()

    l1  = gmsh.model.occ.addLine(pts[0], pts[1])
    l2  = gmsh.model.occ.addLine(pts[1], pts[2])
    l3  = gmsh.model.occ.addLine(pts[2], pts[3])
    l4  = gmsh.model.occ.addLine(pts[3], pts[0])
    l5  = gmsh.model.occ.addLine(pts[4], pts[5])
    l6  = gmsh.model.occ.addLine(pts[5], pts[6])
    l7  = gmsh.model.occ.addLine(pts[6], pts[7])
    l8  = gmsh.model.occ.addLine(pts[7], pts[4])
    l9  = gmsh.model.occ.addLine(pts[0], pts[4])
    l10 = gmsh.model.occ.addLine(pts[1], pts[5])
    l11 = gmsh.model.occ.addLine(pts[2], pts[6])
    l12 = gmsh.model.occ.addLine(pts[3], pts[7])
    gmsh.model.occ.synchronize()

    cl_bot   = gmsh.model.occ.addCurveLoop([ l1,  l2,  l3,  l4])
    cl_top   = gmsh.model.occ.addCurveLoop([ l5,  l6,  l7,  l8])
    cl_back = gmsh.model.occ.addCurveLoop([ l1,  l10, -l5,  -l9])
    cl_front = gmsh.model.occ.addCurveLoop([-l3,  l11,  l7, -l12])
    cl_right  = gmsh.model.occ.addCurveLoop([ l9,  -l8, -l12,  l4])
    cl_left = gmsh.model.occ.addCurveLoop([ l10, l6,  -l11, -l2])
    gmsh.model.occ.synchronize()

    s_bot   = gmsh.model.occ.addPlaneSurface([cl_bot])
    s_top   = gmsh.model.occ.addPlaneSurface([cl_top])
    s_front = gmsh.model.occ.addPlaneSurface([cl_front])
    s_back  = gmsh.model.occ.addPlaneSurface([cl_back])
    s_left  = gmsh.model.occ.addPlaneSurface([cl_left])
    s_right = gmsh.model.occ.addPlaneSurface([cl_right])
    gmsh.model.occ.synchronize()

    sl  = gmsh.model.occ.addSurfaceLoop([s_bot, s_top, s_back, s_front, s_left, s_right])
    vol = gmsh.model.occ.addVolume([sl])
    gmsh.model.occ.synchronize()

    pg0 = gmsh.model.addPhysicalGroup(0, pts)
    gmsh.model.setPhysicalName(0, pg0, "points")

    all_edges = [l1, l2, l3, l4, l5, l6, l7, l8, l9, l10, l11, l12]
    pg1 = gmsh.model.addPhysicalGroup(1, all_edges)
    gmsh.model.setPhysicalName(1, pg1, "edges")

    face_map = {
        "bottom": s_bot,
        "top":    s_top,
        "back":  s_back,
        "front":   s_front,
        "left":   s_left,
        "right":  s_right,
    }
    for name, surf_tag in face_map.items():
        pg = gmsh.model.addPhysicalGroup(2, [surf_tag])
        gmsh.model.setPhysicalName(2, pg, name)

    pg3 = gmsh.model.addPhysicalGroup(3, [vol])
    gmsh.model.setPhysicalName(3, pg3, "volume")

    gmsh.model.mesh.generate(3)
    gmsh.write(str(filepath.with_suffix(".msh")))
    gmsh.finalize()


######## parametric manual
def create_cube_fault_mesh(
    filepath: Path,
    width: float,
    height: float,
    thickness: float,
    mesh_size: float,
    center_z: float = 0.0,
    debug_gui: bool = False, # <-- Add this new parameter
) -> None:
    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", mesh_size)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", mesh_size)
    gmsh.model.add(filepath.stem)

    # --- Geometric Parameters (SSOT for derived values) ---
    z0 = center_z - thickness/2.0
    z1 = center_z + thickness/2.0
    angle_rad = math.radians(53) #case with angle tan(a)>1 or a>45
    b=center_z - height * math.tan(angle_rad) / 2
    p_low_y = (z1-b)/math.tan(angle_rad) #intersection with previous condition bottom and top
    p_high_y = (z0-b)/math.tan(angle_rad)
    
    # --- 1. Points/Vertices (SSOT using descriptive map) ---
    coord_map = {
        "p0": (0.0, 0.0, z0), "p1": (width, 0.0, z0), "p2": (width, height, z0), "p3": (0.0, height, z0),
        "p4": (0.0, 0.0, z1), "p5": (width, 0.0, z1), "p6": (width, height, z1), "p7": (0.0, height, z1),
        "p8_fault": (0.0, p_low_y, z0), "p9_fault": (0.0, p_high_y, z1), "p10_fault": (width, p_high_y, z1), "p11_fault": (width, p_low_y, z0)
    }
    pts = {}
    for name, coord in coord_map.items():
        pts[name] = gmsh.model.occ.addPoint(*coord, mesh_size)
    gmsh.model.occ.synchronize()

    # --- 2. Lines/Edges (SSOT) ---
    lines = {}
    #Plane feature
    lines["l1"] = gmsh.model.occ.addLine(pts["p8_fault"], pts["p11_fault"]); lines["l2"] = gmsh.model.occ.addLine(pts["p11_fault"], pts["p10_fault"])
    lines["l3"] = gmsh.model.occ.addLine(pts["p10_fault"], pts["p9_fault"]); lines["l4"] = gmsh.model.occ.addLine(pts["p9_fault"], pts["p8_fault"]) 
    #conecting lines to plane_top
    lines["l5"] = gmsh.model.occ.addLine(pts["p7"], pts["p9_fault"]); lines["l6"] = gmsh.model.occ.addLine(pts["p9_fault"], pts["p4"])
    lines["l7"] = gmsh.model.occ.addLine(pts["p5"], pts["p10_fault"]); lines["l8"] = gmsh.model.occ.addLine(pts["p10_fault"], pts["p6"]) 
    #conecting lines to plane_bottom
    lines["l9"] = gmsh.model.occ.addLine(pts["p0"], pts["p8_fault"]); lines["l10"] = gmsh.model.occ.addLine(pts["p8_fault"], pts["p3"])
    lines["l11"] = gmsh.model.occ.addLine(pts["p2"], pts["p11_fault"]); lines["l12"] = gmsh.model.occ.addLine(pts["p11_fault"], pts["p1"]) 
    #front
    lines["l13"] = gmsh.model.occ.addLine(pts["p7"], pts["p6"]); lines["l14"] = gmsh.model.occ.addLine(pts["p6"], pts["p2"])
    lines["l15"] = gmsh.model.occ.addLine(pts["p2"], pts["p3"]); lines["l16"] = gmsh.model.occ.addLine(pts["p3"], pts["p7"]) 
    #back
    lines["l17"] = gmsh.model.occ.addLine(pts["p4"], pts["p0"]); lines["l18"] = gmsh.model.occ.addLine(pts["p0"], pts["p1"])
    lines["l19"] = gmsh.model.occ.addLine(pts["p1"], pts["p5"]); lines["l20"] = gmsh.model.occ.addLine(pts["p5"], pts["p4"]) 

    gmsh.model.occ.synchronize()

    # --- 3. Curve Loops (SSOT) ---
    cls = {}
    #plane feature
    cls["cl_fault"] = gmsh.model.occ.addCurveLoop([ lines["l1"], lines["l2"], lines["l3"], lines["l4"]])
    #front
    cls["cl_front"] = gmsh.model.occ.addCurveLoop([ lines["l13"], lines["l14"], lines["l15"], lines["l16"]])
    #back
    cls["cl_back"] = gmsh.model.occ.addCurveLoop([ lines["l17"], lines["l18"], lines["l19"], lines["l20"]])
    #bottom
    cls["cl_bot_b"] = gmsh.model.occ.addCurveLoop([ lines["l9"], lines["l1"], lines["l12"], -lines["l18"]])
    cls["cl_bot_f"] = gmsh.model.occ.addCurveLoop([ lines["l10"], -lines["l15"], lines["l11"], -lines["l1"]])
    #top
    cls["cl_top_b"] = gmsh.model.occ.addCurveLoop([ -lines["l20"], lines["l7"], lines["l3"], lines["l6"]])
    cls["cl_top_f"] = gmsh.model.occ.addCurveLoop([ -lines["l3"], lines["l8"], -lines["l13"], -lines["l5"]])
    #right
    cls["cl_right_b"] = gmsh.model.occ.addCurveLoop([ lines["l4"], -lines["l9"], -lines["l17"], -lines["l6"]])
    cls["cl_right_f"] = gmsh.model.occ.addCurveLoop([ -lines["l4"], -lines["l5"], -lines["l16"], -lines["l10"]])
    #left
    cls["cl_left_b"] = gmsh.model.occ.addCurveLoop([ -lines["l19"], -lines["l12"], lines["l2"], -lines["l7"]])
    cls["cl_left_f"] = gmsh.model.occ.addCurveLoop([ -lines["l2"], -lines["l11"], -lines["l14"], -lines["l8"]])
    
    gmsh.model.occ.synchronize()

    # --- 4. Surfaces (SSOT) ---
    
    sfs = {}
    sfs["s_fault"] = gmsh.model.occ.addPlaneSurface([cls["cl_fault"]])
    
    sfs["s_bot_b"] = gmsh.model.occ.addPlaneSurface([cls["cl_bot_b"]]); sfs["s_bot_f"] = gmsh.model.occ.addPlaneSurface([cls["cl_bot_f"]])
    sfs["s_top_b"] = gmsh.model.occ.addPlaneSurface([cls["cl_top_b"]]); sfs["s_top_f"] = gmsh.model.occ.addPlaneSurface([cls["cl_top_f"]]) 

    sfs["s_right_b"] = gmsh.model.occ.addPlaneSurface([cls["cl_right_b"]]); sfs["s_right_f"] = gmsh.model.occ.addPlaneSurface([cls["cl_right_f"]])
    sfs["s_left_b"] = gmsh.model.occ.addPlaneSurface([cls["cl_left_b"]]); sfs["s_left_f"] = gmsh.model.occ.addPlaneSurface([cls["cl_left_f"]])
    
    sfs["s_back"] = gmsh.model.occ.addPlaneSurface([cls["cl_back"]]);
    sfs["s_front"] = gmsh.model.occ.addPlaneSurface([cls["cl_front"]]); 

    gmsh.model.occ.synchronize()

    # --- 5. Surface Loops and Volumes (SSOT )
  
    sl_d = gmsh.model.occ.addSurfaceLoop([sfs["s_bot_b"], sfs["s_top_b"],sfs["s_back"], sfs["s_left_b"], sfs["s_right_b"],sfs["s_fault"]])
    sl_u = gmsh.model.occ.addSurfaceLoop([sfs["s_bot_f"], sfs["s_top_f"],sfs["s_front"], sfs["s_left_f"], sfs["s_right_f"], sfs["s_fault"]])
        
    vol_u = gmsh.model.occ.addVolume([sl_u])
    vol_d = gmsh.model.occ.addVolume([sl_d])
    gmsh.model.occ.synchronize()

    #debugging
    if debug_gui:
        # Launch the Gmsh GUI with the generated geometry
        # This will block the notebook until the GUI is closed
        print("Launching Gmsh GUI for geometry inspection...")
        gmsh.fltk.run()
        # Clean up Gmsh context but DO NOT proceed to meshing/writing
        gmsh.finalize()
        return # Exit the function here
       
    # --- 6. Physical Groups (Unified SSOT - Creates ALL groups) 

    
    # Dimension 0: Points (all points)
    pg0 = gmsh.model.addPhysicalGroup(0, list(pts.values()))
    gmsh.model.setPhysicalName(0, pg0, "points")

    # Dimension 1: Edges (all edges)
    pg1 = gmsh.model.addPhysicalGroup(1, list(lines.values()))
    gmsh.model.setPhysicalName(1, pg1, "edges")

    # Dimension 2: Surfaces (Boundary Conditions & Internal Fault)
    gmsh.model.addPhysicalGroup(2, [sfs["s_fault"]], name="fault")
    
    gmsh.model.addPhysicalGroup(2, [sfs["s_top_b"],sfs["s_top_f"]], name="top")
    gmsh.model.addPhysicalGroup(2, [sfs["s_bot_b"],sfs["s_bot_f"]], name="bottom")

    gmsh.model.addPhysicalGroup(2, [sfs["s_left_b"],sfs["s_left_f"]], name="left")
    gmsh.model.addPhysicalGroup(2, [sfs["s_right_b"],sfs["s_right_f"]], name="right")

    gmsh.model.addPhysicalGroup(2, [sfs["s_front"]], name="front")
    gmsh.model.addPhysicalGroup(2, [sfs["s_back"]], name="back")

    # Dimension 3: Volumes (Subspaces / Domain)
    gmsh.model.addPhysicalGroup(3, [vol_u], name="top_vol")
    gmsh.model.addPhysicalGroup(3, [vol_d], name="bot_vol")

    # Finalize
    gmsh.model.mesh.generate(3)
    gmsh.write(str(filepath.with_suffix(".msh")))
    gmsh.finalize()
    