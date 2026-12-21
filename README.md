# KMUTNB Faculty of Engineering · Interactive Campus Reconstruction

An interactive, web-ready 3D reconstruction of the Faculty of Engineering precinct at King Mongkut's University of Technology North Bangkok (Bangkok campus).

## Option A — 3D asset

Use `KMUTNB_Engineering_Campus.glb` as the single uploadable asset. It is a self-contained glTF binary with embedded materials and is about 8 MB. `KMUTNB_Engineering_Campus.blend` is the editable Blender source.

## Option B — interactive web scene

Upload the contents of `KMUTNB_Web_Demo.zip` to a static web host, or publish the `site/` folder. The page loads the adjacent GLB and uses Three.js from jsDelivr. Drag to orbit, scroll to zoom, choose a building in the directory, or click a building in the model. The lower controls return to the campus overview, switch to a top view, and toggle labels or the grid.

## Week 03 — Digital Twin viewport

`index.html` is a single-file Three.js viewport for the Week 02 GLB. It uses `SRGBColorSpace`, `RoomEnvironment`, directional lighting and soft shadows. On load, `Box3` measures the GLB, then a centered/scaled `THREE.Group` calibrates the model. Each building receives its own centered pivot group. The controls switch between Perspective and orthographic Isometric views; projected HTML labels, eased camera focus, raycast selection, a building summary, and pivot rotate/reset controls are included. `KMUTNB_Week03_Digital_Twin.zip` contains the page and GLB for submission.

## Scope and modeling notes

The scene includes the Faculty buildings 81–89 plus Building 81.5, the athletics track/field, campus roads, pedestrian paths, courtyards, landscape, lighting, and parked vehicles. The attached roof-plan image was deskewed to a north-up orientation before tracing the building footprints, close spacing, road edges, lawns, and track. Building 81 retains its stepped footprint, projecting upper mass and open approach; Buildings 86 and 88 are taller departmental towers; Building 89 has a modeled dark glazed face, red steel frame, and offset service core. Facades use modeled windows, piers, slabs, fins and structural framing; no photographs are applied to building surfaces.

The attached plan image was used to trace the building layout. The website's faculty directory supplied departmental locations, and supplied/published photographs informed facade details and materials. Heights use published floor counts where available; floor-to-floor dimensions and other building dimensions are proportional estimates. This is a detailed reconstruction, not survey-grade or field-measured CAD.

## References

- Supplied in the project folder: `Map_KMUTNB.jpg` (campus plan and building index), `map-2.png` (engineering precinct diagram and departmental directory), and `Web-MAP-scaled.jpg` (engineering precinct map and floors/departments); supplied photographs of Building 81 and Building 89.
- [Faculty of Engineering — Building Directory](https://www.eng.kmutnb.ac.th/building-directory/)
- [Faculty of Engineering — Campus Visit](https://www.eng.kmutnb.ac.th/campus-visit/)
- [KMUTNB campus map, TGGS Undergraduate Student Handbook 2025](https://tggs.kmutnb.ac.th/wp-content/uploads/2025/07/TGGS_Undergraduate-Student_Handbook_2025-1.pdf)
- [KMUTNB Digital University plan — Building 89 photograph](https://e-project.icit.kmutnb.ac.th/uploads/estimates/650df2abfd912477f5959958d9357059.pdf)
