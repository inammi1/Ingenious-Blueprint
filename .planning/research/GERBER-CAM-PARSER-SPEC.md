# Gerber & CAM Data Parser Specification

**Status:** Research foundation for PCB layout validation tier-2 rules  
**Scope:** Gerber X2/X3, IPC-2581/ODB++, IPC-D-356, centroid/BOM, stack-up integration  
**Target:** Enable 12 engineering rules requiring native CAM data

---

## 1. Gerber X2/X3 Format Overview

### Purpose
Gerber X2/X3 is a vector graphics format for PCB layer data. Unlike X1 (legacy), X2/X3 includes:
- Attribute dictionaries (metadata: layer name, purpose, product, side, copper type)
- Explicit aperture definitions (pad/via/trace primitives)
- Region boundary objects (board outline, keep-in/keep-out zones)
- High-precision coordinate system (micro-inches or mm; no ambiguity)

### File Structure (X2 typical)
```
%FSLAX34Y34*%           ; Format statement: 3.4 = 3 digits left, 4 right (precision)
%MOIN*%                 ; Unit: inches (or %METRIC*% for mm)
G01*                    ; Interpolation: linear
G36*                    ; Region start
10,20*                  ; Coordinate: (1.0", 2.0")
X200Y300D02*            ; Move (no exposure)
X250Y350D01*            ; Draw line to (2.5", 3.5")
G37*                    ; Region end
M02*                    ; End of file
```

### Attribute Dictionary (X2/X3)
```
%TA.AperFunction,ViaPad*%
%TA.Geometry.Diameter,0.008*%
```

Common attributes:
- `.AperFunction` — pad type (ViaPad, CapPad, ConnectorPad, BallPad, TestPad, Fiducial, ViaSite)
- `.Geometry.*` — dimensions (Diameter, Width, Height, etc.)
- `.LayerFunction` — copper/mask/silk (Copper.L1, Copper.L2, SolderMask.Top, Silkscreen.Top, etc.)
- `.SideAssignment` — Top/Bottom/Both
- `.MaterialStackup.*` — dielectric constant, thickness (IPC-A-600 reference)

### Key Parsing Requirements
1. **Format & Unit detection** — Extract from `%FS*%` and `%MO*%` statements
2. **Aperture catalog** — Map aperture codes (D10, D20, ...) to primitives and attributes
3. **Coordinate extraction** — Parse D01/D02/D03 commands with format/unit context
4. **Attribute lookup** — Build symbol→attribute dict; look up ViaPad diameter, pad layer function
5. **Region boundaries** — Extract polygon vertices (board outline, keepout zones)
6. **Layer classification** — Infer layer name/side from filename suffix (`_Cu`, `_SilkS`, etc.) + `.LayerFunction` attribute

### Data Model (pseudocode)
```python
@dataclass
class GerberFile:
    format: str                     # e.g., "34" (3.4 format)
    unit: str                       # "inches" or "mm"
    precision_scale: float          # 1e-6 for inches, 1e-4 for mm
    apertures: Dict[str, Aperture]  # D10 → {type, diameter, attributes}
    regions: List[Polygon]          # Board outline, keepout
    elements: List[GerberElement]   # Traces, pads, vias with coordinates

@dataclass
class Aperture:
    code: str                       # "D10"
    primitive: str                  # "circle", "rectangle", "polygon"
    diameter: float                 # If circle
    width: float                    # If rectangle
    height: float                   # If rectangle
    attributes: Dict[str, str]      # ".AperFunction", ".LayerFunction"

@dataclass
class GerberElement:
    type: str                       # "trace", "pad", "via", "region"
    aperture_code: str              # Reference to apertures[]
    coordinates: List[Tuple[float, float]]
    exposure: str                   # "on" (D01) or "off" (D02)
```

---

## 2. IPC-D-356 Netlist Format

### Purpose
IPC-D-356 defines test point locations and electrical connectivity. Not the CAD netlist, but the **test-fixture perspective**: where to probe, what traces are connected.

### File Structure (Fixed-width format)
```
C   COMPONENT-001   U1          IC DIP-14 (or other)
N 001 GND
N 002 +5V
N 003 SIGNAL_A
P 004 2         0.100  0.200    VIA    (Via at 0.1", 0.2")
P 005 5         0.150  0.250    TESTPAD
J 010 J1-1      0.500  0.500    (Connector pin)
T 001 GND       0.050  0.050    (Test point)
S +5V
```

Key sections:
- **C** — Component header (ID, name, package, etc.)
- **N** — Net reference (connectivity; used by P/J/T to declare what net they connect to)
- **P** — Probe point (via or test pad with XY and aperture info)
- **J** — Jumper/connector pin
- **T** — Dedicated test point
- **S** — Section marker (GND, +5V, etc. for grouping)

### Parsing Strategy
1. **Extract test points** — All P/T entries with XY coordinates and net assignment
2. **Build net inventory** — Collect all unique net names (GND, VCC, signals)
3. **Cross-reference with schematic** — Match nets to symbols/pins for DFT analysis
4. **Trace probe coverage** — Count test points per net; flag under-tested signals

### Data Model
```python
@dataclass
class IPCDNetlist:
    components: Dict[str, Component]  # U1 → {name, package, pins}
    nets: Dict[str, List[str]]         # "GND" → [U1-1, U1-14, TP1, Via123]
    test_points: List[TestPoint]       # All P/T entries

@dataclass
class TestPoint:
    net_name: str
    x: float
    y: float
    type: str                         # "VIA", "TESTPAD", "CONNECTOR"
    aperture: str                     # Size/shape reference
```

---

## 3. Centroid & BOM Data

### Centroid File (IPC-D-350 or CSV variant)
```csv
Ref,Value,Package,X,Y,Rotation,Side
U1,STM32H743,BGA176,25.4,50.8,0,Top
C1,100nF,0603,10.2,25.4,90,Top
R1,10k,0805,15.3,30.5,270,Top
R2,10k,0805,15.3,35.6,270,Bottom
```

Parsing requirements:
- **Designator → XY mapping** — Enables placement validation (component not on copper keepout, minimum spacing, fiducial alignment)
- **Side inference** — Top/Bottom matches PCB layout side assumptions
- **Rotation** — For 0°/90°/180°/270° validation; matters for test point reach

### BOM (Bill of Materials)
```csv
Ref,MPN,Qty,Value,Package,Supplier,Lead Time
U1,STM32H743VI,1,Microcontroller,BGA176,Supplier-A,8 weeks
C1-C10,GRM31CR61A107KA19L,10,100nF,0603,Supplier-B,2 weeks
R1,CRCW060310K0FKEA,1,10k,0603,Supplier-C,1 week
```

Parsing requirements:
- **Reference ranges** — Parse "R1-R10" → [R1, R2, ..., R10]
- **Unique part inventory** — Group by MPN; count reals for each part type
- **Cross-check with layout** — All R1-R10 references must exist in extracted drawing
- **Supply chain context** — Availability, lead time (metadata for compliance tracking)

---

## 4. Stack-up & Impedance Data

### Stack-up Definition (IPC-A-600 / Fabrication Notes)
```
Layer 1:  Signal (35µm Cu, 70µm finished)
Dielectric (0.10mm FR-4, εr=4.5)
Layer 2:  Ground Plane
Dielectric (0.70mm FR-4, εr=4.5)
Layer 3:  Signal
Dielectric (0.10mm FR-4, εr=4.5)
Layer 4:  Power Plane
```

Parsing strategy:
- **Layer ordering** — Extract layer names and dielectric thickness
- **Trace width ↔ impedance mapping** — Single-ended 50Ω, differential 100Ω rules
- **Creepage/clearance context** — Via size, trace spacing constrained by impedance

### Impedance Control Table
```
Trace Type          Width   Space   Target Impedance   Tolerance
L1 Single-Ended     0.15mm  0.20mm  50Ω ±10%          ✓
L2-L3 Differential  0.20mm  0.30mm  100Ω ±10%         ✓
Via Antipad         0.50mm  0.30mm  —                 ✓
```

---

## 5. IPC-2581 / ODB++ (Modern Alternative)

### Overview
IPC-2581 is an XML-based format that bundles Gerber, netlist, BOM, centroid, stack-up, and metadata into a single package.

**Advantages:**
- Single source-of-truth for all manufacturing data
- Explicit metadata (layer purposes, side assignments, version/timestamp)
- Embedded rules engine (DFM, trace width, clearance constraints)

**Trade-offs:**
- Larger file size; more parsing complexity
- Not all vendors export complete IPC-2581 yet
- XML parsing required (vs. line-by-line Gerber)

### Parser Scope (MVP)
For this phase, prioritize **Gerber X2 + separate CSV files** (more common in supply chains). IPC-2581 support can be added as a fallback later.

---

## 6. Schematic & Net-List Integration

### Schematic (KICAD, EAGLE, Altium format)
```
Symbol: U1, Library: STM32H7xx
  Pin 1: PA0 (GPIO)
  Pin 2: PA1 (GPIO)
  ...
  Pin 14: GND

Net: GND (connected to U1-14, C1-2, C2-2, ...)
Net: +5V (connected to U1-1, U2-1, ...)
Net: SIGNAL_A (U1-3 → U2-5)
```

Parsing requirements:
- **Symbol ↔ reference map** — U1 is STM32H743; C1 is 100nF, etc.
- **Net ↔ pin map** — Every pin connected to exactly one net
- **Connectivity check** — All signals routed to logical destinations (no floating pins)

### Integration Points
1. **Cross-reference BOM** — Symbol value matches BOM Ref/MPN
2. **Validate test-point assignment** — IPC-D-356 test points cover critical nets (power, reset, I2C, SPI, clocks)
3. **DFT coverage** — Ensure all signal nets have at least one probe point
4. **Dangling net detection** — Flag nets in schematic but not routed on PCB, or vice versa

---

## 7. 12 Engineering Rules (CAM-Requiring Tier)

### Rule Implementation Strategy

Each rule requires specific CAM data input:

| Rule | Input Data | Check | Status |
|------|------------|-------|--------|
| **LAY-GEOM-001** Trace Width | Gerber apertures + Stack-up | All signal traces ≥ design min (typically 0.15mm) | `geom_check` |
| **LAY-GEOM-002** Trace Spacing | Gerber regions + Stack-up | All copper-copper spacing ≥ design min (typically 0.20mm) | `spacing_check` |
| **LAY-GEOM-003** Via Diameter | Gerber vias + IPC-A-600 | Via size ≥ min (0.30mm) and ≤ max (0.50mm) | `via_check` |
| **LAY-GEOM-004** Annular Ring | Gerber via pads + layer gaps | Ring ≥ min (0.15mm) on all layers | `annular_check` |
| **LAY-SIGNAL-001** Impedance Match | Trace width + Stack-up + rules table | Single/differential traces match 50Ω/100Ω target ±10% | `impedance_check` |
| **LAY-SIGNAL-002** Creepage/Clearance | IPC-A-600 + voltage table + traces | HV traces maintain clearance per UL/IEC 61010/61348 | `creepage_check` |
| **LAY-POWER-001** Current Capacity | Trace width + Current rules + BOM | Power traces sized for max current per layer | `current_check` |
| **LAY-POWER-002** Thermal Via | Stack-up + Via density | Thermal vias adequate for high-power components | `thermal_check` |
| **LAY-DFT-001** Test Coverage | IPC-D-356 + Schematic nets | All signal nets have ≥1 probe point | `dft_coverage` |
| **LAY-DFT-002** Fiducial Placement | Centroid + Board outline | Fiducials positioned for pick-and-place alignment | `fiducial_check` |
| **LAY-ASSEMBLY-001** Component Spacing | Centroid + BOM package dims | Placed components don't overlap; min spacing for rework | `spacing_assembly` |
| **LAY-BOARD-001** Keepout Zones | Gerber regions + Centroid + Connector footprints | All components within keepout boundaries | `keepout_check` |

### Python Implementation Sketch
```python
def evaluate_cam_rules(gerber: GerberFile, centroid: CentroidData, 
                       ipc_d356: IPCDNetlist, bom: BOMData, 
                       stack_up: StackUp, design_rules: DesignRules) -> List[RuleResult]:
    """Evaluate all 12 CAM-requiring rules."""
    results = []
    
    # LAY-GEOM-001: Trace Width
    min_trace = design_rules.min_trace_width
    wide_traces = [t for t in gerber.traces if t.width >= min_trace]
    results.append(rule_result(
        "LAY-GEOM-001",
        "Trace Width Check",
        "pass" if len(wide_traces) == len(gerber.traces) else "fail",
        f"{len(wide_traces)}/{len(gerber.traces)} traces meet min {min_trace}mm"
    ))
    
    # LAY-SIGNAL-001: Impedance Match
    impedance_map = stack_up.trace_impedance_table
    mismatched = []
    for trace in gerber.traces:
        layer = trace.layer
        expected_z = impedance_map.get(layer, {})
        if not impedance_matches(trace.width, expected_z):
            mismatched.append(trace)
    results.append(rule_result(
        "LAY-SIGNAL-001",
        "Impedance Match (50Ω/100Ω ±10%)",
        "pass" if not mismatched else "fail",
        f"{len(mismatched)} traces out of impedance spec" if mismatched else "All matched"
    ))
    
    # LAY-DFT-001: Test Coverage
    coverage = compute_dft_coverage(ipc_d356.test_points, ipc_d356.nets)
    results.append(rule_result(
        "LAY-DFT-001",
        "Test Point Coverage",
        "pass" if coverage >= 0.95 else "flag",  # Flag if <95% nets covered
        f"{coverage*100:.1f}% signal nets have probe points"
    ))
    
    return results
```

---

## 8. Implementation Roadmap

### Phase 1: Parser Infrastructure (Week 1-2)
- ✓ Gerber X2 tokenizer & aperture catalog
- ✓ IPC-D-356 line parser + net/test-point extractor
- ✓ CSV BOM/centroid loader
- ✓ Stack-up & impedance table parser
- ✓ Data validation (unit consistency, coordinate bounds)

### Phase 2: Rule Engines (Week 2-3)
- Geometry checks (trace width, spacing, via diameter, annular ring)
- Signal integrity (impedance, creepage/clearance)
- Power (current, thermal vias)
- DFT & assembly (test coverage, fiducials, keepout)

### Phase 3: Integration & Validation (Week 3-4)
- Cross-reference Gerber ↔ IPC-D-356 ↔ BOM ↔ centroid
- Schematic net-list matching (if available)
- Generate compliance report (pass/fail/flag for each rule)
- Visual evidence (render trace density, via map, test-point distribution)

### Phase 4: Continuous Improvement
- Handle ODB++ and IPC-2581 (fallback parsers)
- Electrical rule checking (ERC) from schematic
- Manufacturing partner DFM rules (per-vendor thresholds)
- Real-time design feedback (what traces are critical to redesign?)

---

## 9. Dependencies & Tools

```python
# Core parsing
import re                          # Gerber tokenization
import csv                         # BOM/centroid loading
import json                        # Stack-up/rules table
from pathlib import Path

# Optional (future)
import xml.etree.ElementTree as ET # IPC-2581 parsing
import numpy as np                 # Geometry calculations
import shapely.geometry            # Polygon operations (keepout zones)

# Validation
from dataclasses import dataclass
from typing import List, Dict, Tuple
```

---

## 10. Acceptance Criteria

✓ Gerber X2 parser successfully extracts all vias, traces, pads with coordinates  
✓ IPC-D-356 parser maps all test points to net names  
✓ BOM/centroid loaders tolerate CSV variants (trailing whitespace, quoted fields)  
✓ Stack-up parser infers layer order and dielectric thickness  
✓ All 12 CAM-requiring rules execute without errors  
✓ Rule results include quantitative evidence (e.g., "42/50 traces pass width check")  
✓ Visual evidence renders (trace width distribution, via heatmap, test-point coverage map)  
✓ Unit consistency validated across all inputs (mm vs. inches)  

---

**Next:** Build Phase 1 parsers; validate against 15007E reference data if available.
