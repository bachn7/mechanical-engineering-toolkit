# Mechanical Engineering Toolkit

An educational open-source toolkit for mechanical engineering students. It brings together six small, transparent engineering models in a browser-based Python interface.

## Quick start

Requires Python 3.10 or later. From the project directory:

```bash
python -m venv .venv
```

Activate on Windows PowerShell: `.\.venv\Scripts\Activate.ps1` (or use `.venv\Scripts\python.exe` directly). On Linux/macOS: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. Select a calculation module in the sidebar. Input labels specify units; the calculation library uses SI units except that the Mohr circle accepts any consistent stress unit.

## Models and assumptions

| Module | Equations and scope |
|---|---|
| Axial loading | Stress F/A; strain stress/E; elongation strain × length. Uniform linear elastic bar. |
| Beam bending | Euler–Bernoulli, rectangular cross-section, I=bh³/12. Simply supported center point load: M=FL/4, deflection=FL³/(48EI). Cantilever tip load: M=FL, deflection=FL³/(3EI). Small deflections only. |
| Mohr circle | Plane stress: center=(σx+σy)/2, radius=sqrt(((σx−σy)/2)²+τxy²). Principal stresses center ± radius. In-plane maximum shear is radius. |
| Helical spring | Close-coiled compression spring, k=Gd⁴/(8D³n), Wahl-corrected wire shear stress. No fatigue, buckling or solid-height checks. |
| Thermodynamics | Ideal gas p=mRT/V and sensible heat Q=m cp ΔT; constant cp, no phase change. |
| FEM | Uniform 1D axial bar, linear two-node elements, fixed left end and right-end point load. Reduced tridiagonal stiffness system solved numerically and compared with the analytical solution. |

## Validation

```bash
python -m unittest discover -s tests -v
```

Example: a 1 m bar with 100 mm² area, E=200 GPa and a 10 kN tensile force has stress 100 MPa, strain 0.0005 and elongation 0.5 mm. The FEM solution reproduces this result for different mesh sizes.

The test suite includes closed-form reference cases and invalid-input checks. These are educational checks, not independent professional validation.

## Roadmap

Potential future contributions: unit conversion, material database with traceable references, additional beam load cases, variable cross-section FEM, German translations and broader test coverage.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please include assumptions, units and a reference calculation for new models.

## Limitations

This is an initial educational release, not certified design software. It does not replace engineering judgment, applicable standards, safety factors or independent verification. Do not rely on it for safety-critical decisions. No adoption metrics or external contributions are claimed. Initial implementation prepared with AI assistance.

## License

MIT, see [LICENSE](LICENSE).
