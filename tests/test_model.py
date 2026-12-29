import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import model as m

def near(a, b, tol): assert abs(a - b) <= tol * abs(b), (a, b)

# Published anchors
assert 1.5 <= m.REL_DENSITY <= 2.0                       # refinery sheet: 1.5 to 2.0 times air
lel = 1 / (m.X_C3 / 2.1 + (1 - m.X_C3) / 1.8); near(lel, m.LEL, .08)   # Le Chatelier
near(1.5 * 0.45359 / 37.854 / 507 * 1e6 * 44.10 / 62.13 * .35, 9, .05) # patent: 1.5 lb/10,000 gal gives about 9 ppm
# Internal consistency
near(m.leak_low(1) / m.leak_low(.5), 4, 1e-9)
near(m.leak_high(1) / m.leak_high(.5), 4, 1e-9)
assert m.leak_high(.5) > 10 * m.leak_low(.5)
t = m.hours_to(1.8, 60, 2.25, .5); near(m.concentration(60, t, 2.25, .5), 1.8, 1e-9)
assert m.hours_to(1.8, 1, 2.25, .5) is None
near(m.upper_bound(59), .05, .02); assert m.trials_needed(.05) == 59 and m.trials_needed(.01) == 299
near(m.ppv(.001, 1, .01), .091, .01)
assert m.odorant_vapour(.1) > m.odorant_vapour(1)
near(m.visible_load(), 100, 1e-9)
near(m.ageing_factor(80, 60, 60), 1, 1e-9)
# The published page must match the code
import build
page = (pathlib.Path(build.__file__).parent / 'index.html').read_text()
assert page == build.render(), 'index.html is stale: run python3 build.py'
assert '{{' not in page and '[[' not in page
print('all checks passed')
