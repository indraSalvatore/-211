"""Preserve original IFC identities, relationships and untouched swept solids."""

import ifcopenshell as ifc


def export(base, dest, data, original, layers, color):
    m = ifc.open(str(base))
    by_name = {e.Name: e for e in m.by_type("IfcProduct") if e.Representation}
    ctx = m.by_type("IfcGeometricRepresentationContext")[0]
    styles = {s.Name: s for s in m.by_type("IfcSurfaceStyle")}
    for name, material in data["materials"].items():
        if original["materials"].get(name) == material:
            continue
        rgb, alpha = color(material)
        shade = m.createIfcSurfaceStyleShading(
            m.createIfcColourRgb(name, *rgb), 1.0 - alpha
        )
        if name in styles:
            styles[name].Styles = [shade]
        else:
            styles[name] = m.createIfcSurfaceStyle(name, "BOTH", [shade])

    def solid(part, mat=None):
        pts = [m.createIfcCartesianPoint(list(map(float, p))) for p in part["xy"]]
        line = m.createIfcPolyline(pts + pts[:1])
        profile = m.createIfcArbitraryClosedProfileDef("AREA", None, line)
        lo, hi = map(float, part["z"])
        pos = m.createIfcAxis2Placement3D(m.createIfcCartesianPoint([0.0, 0.0, lo]))
        body = m.createIfcExtrudedAreaSolid(
            profile, pos, m.createIfcDirection([0.0, 0.0, 1.0]), hi - lo
        )
        if mat:
            m.createIfcStyledItem(body, [styles[mat]], None)
        return body

    for layer in layers:
        if original[layer].keys() - data[layer].keys():
            raise ValueError("Keep existing IFC element IDs in " + layer)
        for key, groups in data[layer].items():
            name = layer + "__" + key
            if name not in by_name:
                if layer != "Furniture":
                    raise ValueError(name)
                (rel,) = m.by_type("IfcRelContainedInSpatialStructure")
                shape = m.createIfcShapeRepresentation(ctx, "Body", "SweptSolid", [])
                obj = m.createIfcFurniture(
                    ifc.guid.new(),
                    Name=name,
                    ObjectPlacement=m.createIfcLocalPlacement(
                        rel.RelatingStructure.ObjectPlacement,
                        m.createIfcAxis2Placement3D(
                            m.createIfcCartesianPoint([0.0, 0.0, 0.0])
                        ),
                    ),
                    Representation=m.createIfcProductDefinitionShape(
                        None, None, [shape]
                    ),
                )
                rel.RelatedElements = list(rel.RelatedElements) + [obj]
            else:
                obj = by_name[name]
            if layer == "Rooms":
                info = data["room_info"][key]
                obj.LongName = info["name"]
                for rel in obj.IsDefinedBy:
                    props = rel.RelatingPropertyDefinition
                    if props.Name == "BTI_Areas":
                        for prop in props.HasProperties:
                            value = info[
                                "net_m2"
                                if prop.Name == "CalculatedArea"
                                else "design_m2"
                            ]
                            prop.NominalValue = m.createIfcAreaMeasure(float(value))
                    if props.Name == "Qto_SpaceBaseQuantities":
                        props.Quantities[0].AreaValue = float(info["net_m2"])
            if groups != original[layer].get(key):
                obj.Representation.Representations[0].Items = [
                    solid(part, mat) for mat, parts in groups.items() for part in parts
                ]
    for key, part in data["ifc_openings"].items():
        if part != original["ifc_openings"][key]:
            by_name[key].Representation.Representations[0].Items = [solid(part)]
    m.write(str(dest))
