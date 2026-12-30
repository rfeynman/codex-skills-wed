"""Geometry and sampling primitives for axisymmetric electrostatic studies."""
import math


def polar(r, z, radius, angle):
    theta = math.radians(angle)
    return r + radius * math.cos(theta), z + radius * math.sin(theta)


def check_loop(arcs, tolerance=1e-8):
    """Closed tangent arcs (r0,z0,radius,start_deg,end_deg), with signed sweeps."""
    if not arcs:
        raise ValueError("Empty contour")
    for prev, cur in zip(arcs[-1:]+arcs[:-1], arcs):
        if not all(map(math.isfinite,cur)) or cur[2] <= 0 or not 0 < abs(cur[4]-cur[3]) <= 90.00001:
            raise ValueError(f"Invalid arc or sweep {cur}")
        if math.dist(polar(*prev[:3], prev[4]), polar(*cur[:4])) > tolerance:
            raise ValueError(f"Contour gap before {cur}")
        sign = math.copysign(1, (prev[4]-prev[3])*(cur[4]-cur[3]))
        if sign*math.cos(math.radians(prev[4]-cur[3])) < 1-1e-10:
            raise ValueError(f"Tangent mismatch before {cur}")


def am_loop(arcs, reflect_sum=None):
    """Emit &PO records. To reflect z about H/2, pass reflect_sum=H."""
    check_loop(arcs)
    def axial(z):
        return z if reflect_sum is None else reflect_sum-z
    x, y = polar(*arcs[0][:4])
    out = [f"&PO X={x:.10f}, Y={axial(y):.10f} &"]
    for r,z,radius,a,b in arcs:
        angle = b if reflect_sum is None else -b
        out.append(f"&PO NT=2, X0={r:.10f}, Y0={axial(z):.10f}, R={radius:.10f}, THETA={angle:.10f} &")
    return "\n".join(out)


def worst_cases(rows, required, metrics):
    """Rank complete candidates by their worst magnitude on a common mesh set.
    Rows contain candidate, mesh and the named nonnegative same-unit field metrics.
    Use compare_limits.py for different thresholds or cases with dissimilar limits.
    """
    table = {}
    required = set(required)
    if not required or not metrics:
        raise ValueError("Specify mesh identifiers and field metrics")
    for row in rows:
        key, mesh = row["candidate"], row["mesh"]
        if mesh not in required:
            continue
        by_mesh = table.setdefault(key,{})
        if mesh in by_mesh or row.get("error"):
            raise ValueError(f"Duplicate or failed sample {key}, {mesh}")
        fields = [(float(row[k]), k) for k in metrics]
        if any(not math.isfinite(v) or v < 0 for v,k in fields):
            raise ValueError("Expected finite nonnegative field magnitudes")
        by_mesh[mesh] = max(fields)
    ranking = []
    for key, data in table.items():
        if data.keys() != required:
            raise ValueError(f"Incomplete mesh coverage for {key}")
        peak, field, mesh = max((v,k,m) for m,(v,k) in data.items())
        ranking.append(dict(candidate=key, worst=peak, metric=field, mesh=mesh))
    if not ranking:
        raise ValueError("No matching candidates")
    return sorted(ranking, key=lambda item:item["worst"])
