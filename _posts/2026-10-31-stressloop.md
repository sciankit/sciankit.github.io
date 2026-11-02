---
title: "StressLoop: an agent that writes CAD code and checks it with FEA"
description: "How StressLoop writes CadQuery code for a part, meshes and solves it with gmsh and CalculiX, and resizes it until it carries its load."
tags: [LLM agents, Agentic CAD, FEA, CadQuery]
toc: true
math: true
---

Before my PhD I spent about five years designing hardware: a Baja SAE vehicle, an emission-control system for diesel generators, and a vacuum-tube test facility for Avishkar Hyperloop. Much of that work was one loop. Draw the part, mesh it, solve it, find the hotspot, change a thickness or a fillet, and solve again.

StressLoop hands that loop to an agent. It writes CadQuery code for a load-bearing part, meshes the part with gmsh, solves it with CalculiX, and revises the design until the part carries its load at the lowest mass. So far every result comes from a rule-based baseline; the LLM designer has not been run against a real model yet. The code is not public yet.

## Why the agent writes code

Each pass produces a short CadQuery script and a STEP file. You can read the script, change a dimension and run it again. The STEP file opens in standard CAD tools.

The spec says what the part must do, not what it looks like. It is a Pydantic model, `DesignSpec`: an envelope the part must fit inside, keep-out boxes that must stay empty, support and load regions, a material, a safety factor and an optional deflection limit. Agent outputs and FEA results are Pydantic models too, so every message in the loop can be checked.

## One pass through the loop

Every iteration runs the same pipeline, in `stressloop/evaluate.py`:

1. **Build.** The script may import only `cadquery` and `math`. It runs in a separate process with a timeout and must assign one connected, valid solid to `result`.
2. **Check the geometry.** The part must stay inside the envelope, and a boolean intersection checks that each keep-out box holds no material.
3. **Mesh.** gmsh makes quadratic tetrahedra (C3D10) about half a wall thick, with the wall thickness estimated as $$2V/A$$.
4. **Solve.** Nodes in a support region are fully fixed, and each load is a uniform traction on the surface inside its region. CalculiX runs a linear static analysis.
5. **Judge.** The stress ratio is the peak von Mises stress over the allowable stress, yield divided by the safety factor.[^bc] A design passes if the ratio is at most 1 and the deflection is within its limit.

The loop stops when a passing design uses at least 85% of its stress or deflection limit, when the designer has nothing left to change, or at an iteration cap. The lightest passing design wins. A FastAPI web tool shows each iteration in a 3D von Mises plot (three.js).

I checked the FEA against beam theory first. For a 100&nbsp;×&nbsp;20&nbsp;×&nbsp;10&nbsp;mm steel cantilever with a 500&nbsp;N tip load, the FEA tip deflection is 0.4745&nbsp;mm, 1.1% from the 0.480&nbsp;mm that Euler–Bernoulli theory plus Timoshenko shear predicts.

## Two designers

StressLoop has two interchangeable designers: a rule-based baseline and an LLM mode.

### The rule-based baseline

The baseline sizes a parametric template with no LLM involved. For a wall bracket, the template is an L-shape with a filleted inside corner. This is its first-pass script, with line breaks added to fit the page:

```python
import cadquery as cq

# L-bracket: top leg carries the shelf, wall leg is bolted to the wall
L, W, H = 100.0, 40.0, 80.0
t_top, t_wall, r = 8.000, 8.000, 3.000
top = (
    cq.Workplane("XY")
    .box(L, W, t_top, centered=(False, True, False))
    .translate((0, 0, -t_top))
)
wall = (
    cq.Workplane("XY")
    .box(t_wall, W, H, centered=(False, True, False))
    .translate((0, 0, -H))
)
body = top.union(wall)
# fillet the inside corner, where bending stress concentrates
result = (
    body.edges(cq.selectors.NearestToPointSelector((t_wall, 0, -t_top)))
    .fillet(r)
    if r > 0
    else body
)
```

After each solve it rescales the walls with a fully-stressed-design rule. If stress goes as $$1/t^n$$ ($$n = 2$$ in bending, 1 under axial load), scaling a wall by $$(r_\sigma / 0.95)^{1/n}$$ brings the stress ratio $$r_\sigma$$ to 0.95. With a deflection limit, the same rule runs on the deflection ratio $$r_\delta$$ ($$n = 3$$ in bending) and the larger factor wins. Each step is clipped to 0.75–1.5 times the current value and to the template's bounds:

$$
\begin{aligned}
s &= \max\left[\left(\frac{r_\sigma}{0.95}\right)^{1/n_\sigma},\ \left(\frac{r_\delta}{0.95}\right)^{1/n_\delta}\right] \\
t &\leftarrow \operatorname{clip}\big(t \cdot \operatorname{clip}(s,\ 0.75,\ 1.5),\ t_{\min},\ t_{\max}\big)
\end{aligned}
$$

Here is the same rule in `stressloop/agents/bare.py`, trimmed:

```python
TARGET = 0.95  # aim just below the limits
MAX_STEP = (0.75, 1.5)  # per-iteration scale limits

scale_s = {
    k: (ev.stress_ratio / TARGET) ** (1 / ns)
    for k, (ns, _) in tpl.sizing.items()
}
scale = dict(scale_s)
if ev.displacement_ratio is not None:
    for k, (_, nd) in tpl.sizing.items():
        scale[k] = max(scale[k],
                       (ev.displacement_ratio / TARGET) ** (1 / nd))
for k, s in scale.items():
    s = min(max(s, MAX_STEP[0]), MAX_STEP[1])
    lo, hi = tpl.bounds[k]
    p[k] = round(min(max(p[k] * s, lo), hi), 3)
```

It also grows the fillet when the stress hotspot sits at the inside corner, up to 60% of the thinner wall.

### The LLM designer

The LLM mode replaces the template with four Gemini subagents, each a system prompt plus a Pydantic output schema:

- **SpecWriter** turns a plain-English description into a `DesignSpec`.
- **Designer** writes the first CadQuery script.
- **Repairer** fixes a script that fails to build or mesh, up to twice per iteration.
- **Reviser** reads the spec, the history and the latest FEA results, and writes a revised script.

## What the baseline run showed

The first benchmark is a 40&nbsp;mm wide aluminum 6061 shelf bracket, bolted to a wall by its back face. A 2&nbsp;kN shelf load presses on the top face between 75 and 100&nbsp;mm from the wall. The safety factor is 1.5 and the deflection limit is 1.5&nbsp;mm.

The baseline started from 8&nbsp;mm walls and a 3&nbsp;mm fillet. After 4 CAD-to-FEA passes of about 5&nbsp;s each, it reached a feasible bracket with 13.2&nbsp;mm walls and a 5&nbsp;mm fillet, at 97% of its allowable stress.

{% include blog/figure.html src="/assets/photos/tools/stressloop-wall-bracket.jpg" width=2000 height=1500 alt="StressLoop's 3D viewer: an L-shaped bracket shaded by von Mises stress, from dark blue (low) to green and yellow (higher) along the top of the arm near the wall. An orange arrow presses down on the end of the arm. A color scale runs from 0 to 184 MPa." caption="The final wall bracket after 4 CAD-to-FEA passes in the rule-based baseline mode: von Mises stress under the 2&nbsp;kN shelf load." class="wide" %}

| Part | Load | Baseline result |
| --- | --- | --- |
| Wall bracket, Al 6061 | 2&nbsp;kN on the shelf, 100&nbsp;mm reach | 0.238&nbsp;kg after 4 iterations, stress ratio 0.97 |
| Tension tab, S355 steel, 12&nbsp;mm hole kept open | 20&nbsp;kN pull | 0.272&nbsp;kg after 2 iterations, stress ratio 0.95 |

## What comes next

A template can only change the dimensions it was given. The next step is to run the LLM mode against the live Gemini API. So far only a fake client in the tests has exercised it, so I have no results from it yet. The question is whether free-form code can beat the baseline masses with shapes a template cannot express, such as gussets, pockets and local bosses.

The analysis has limits too: linear elastic statics, fully fixed supports, no contact or bolt preload. Linear buckling matters for thin walls, so it comes next, with several load cases per part.

[^bc]: The peak is taken outside a band of 1.5 elements around the supports and load patches, where boundary conditions make the stress singular. The raw maximum is still reported.
