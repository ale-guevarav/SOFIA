"""Soportes de los marcadores ArUco (versión armadura) y pin de 5 mm.

Cada soporte se pega con su V a la punta del hexágono de la base de su esquina; la cara del
marcador queda a 75 mm de la mesa. A va en ID 0 e ID 2 (girado 180°), B en ID 1 e ID 3.
Requiere: pip install trimesh manifold3d numpy. Uso: python soportes_aruco.py
"""
import math, numpy as np, trimesh
from manifold3d import Manifold, CrossSection, OpType
C30 = math.cos(math.radians(30))
AP = 67.0; RB = AP / C30; HOLG = 0.4          # base: hexágonos de 134 mm de lado a lado; holgura de la V
OUT = 48.6; ZTOP = 75.0; ZPAPEL = 74.4; ZF = 72.0
# --- V que se pega a la base
H_PARED, T_PARED = 20.0, 5.0
RANURA_ALTO, RANURA_Z = 6.0, 11.0      # ranura ovalada de 6 mm, centrada a 11 mm de la mesa
BT = 39.0                               # medio lado del marco arriba
HUB = 7.0                               # medio lado del nodo central abajo

def cubo(p, w, h=None):
    h = w if h is None else h
    return Manifold.cube((w, w, h)).translate((p[0]-w/2, p[1]-w/2, p[2]-h/2))
def barra(p, q, w): return Manifold.batch_hull([cubo(p, w), cubo(q, w)])
def barra_piso(p, q, w, h=4.0):
    return Manifold.batch_hull([cubo((p[0], p[1], h/2), w, h), cubo((q[0], q[1], h/2), w, h)])
def hexprism(cx, cy, r, z0, z1):
    pts = [(cx + r*math.cos(math.radians(90+60*k)), cy + r*math.sin(math.radians(90+60*k))) for k in range(6)]
    return Manifold.extrude(CrossSection([pts]), z1 - z0).translate((0, 0, z0))
def pared(L):
    w = Manifold.cube((L + 3, T_PARED, H_PARED)).translate((-3, HOLG, 0))
    r = RANURA_ALTO / 2
    def cil(u):   # cilindro que atraviesa la pared (eje perpendicular a la pared)
        return Manifold.cylinder(T_PARED + 2, r, r, 48).rotate((-90, 0, 0)).translate((u, HOLG - 1, RANURA_Z))
    ran = Manifold.batch_hull([cil(5 + r), cil(L - 5 - r)])   # ranura ovalada
    return (w - ran).rotate((0, 0, -30))
def anillo(cx, cy, half, w, z0, z1):
    o = Manifold.cube((2*half, 2*half, z1-z0)).translate((cx-half, cy-half, z0))
    i = Manifold.cube((2*half-2*w, 2*half-2*w, z1-z0+2)).translate((cx-half+w, cy-half+w, z0-1))
    return o - i

def soporte(dx, Lmas, Lmenos):
    cx, cy = dx, OUT
    partes = [pared(Lmas), pared(Lmenos).mirror((1, 0, 0))]
    hub = (cx, cy, 3.0)
    partes.append(Manifold.cube((2*HUB, 2*HUB, 6)).translate((cx-HUB, cy-HUB, 0)))
    arriba = [(cx+sx*BT, cy+sy*BT) for sx, sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for k in range(4):
        t0, t1 = arriba[k], arriba[(k+1) % 4]
        partes.append(barra(hub, (t0[0], t0[1], ZF), 5))                          # vigas a las esquinas
        partes.append(barra(hub, ((t0[0]+t1[0])/2, (t0[1]+t1[1])/2, ZF), 3.5))     # vigas a medio lado
        for f in (0.25, 0.75):                                                     # vigas a 1/4 y 3/4 de cada lado
            partes.append(barra(hub, (t0[0]+(t1[0]-t0[0])*f, t0[1]+(t1[1]-t0[1])*f, ZF), 3))
        partes.append(barra(hub, ((t0[0]+cx)/2, (t0[1]+cy)/2, ZF), 3))             # viga a media X
    partes.append(barra(hub, (cx, cy, ZF), 4))                                     # poste central
    # marco hueco con X y escalón para la hoja de 80 mm
    partes.append(anillo(cx, cy, 42, 1.8, ZF-1, ZTOP))
    partes.append(anillo(cx, cy, 40.2, 3, ZF-1, ZPAPEL))
    zc, hc = (ZF-1+ZPAPEL)/2, ZPAPEL-ZF+1
    for p, q in [((-38,-38),(38,38)), ((-38,38),(38,-38))]:
        partes.append(Manifold.batch_hull([cubo((cx+p[0], cy+p[1], zc), 3, hc), cubo((cx+q[0], cy+q[1], zc), 3, hc)]))
    # brazo: triángulo que nace ancho en la V y se cierra en el nodo central
    ini = np.array([0.0, 4.0]); fin = np.array([cx, cy])
    u = (fin - ini) / np.linalg.norm(fin - ini); n = np.array([-u[1], u[0]])
    L = np.linalg.norm(fin - ini); N = max(2, round(L / 30))
    A = [ini + n*12*(1-i/N) + u*L*i/N for i in range(N+1)]
    B = [ini - n*12*(1-i/N) + u*L*i/N for i in range(N+1)]
    partes += [barra_piso(A[0], A[-1], 4), barra_piso(B[0], B[-1], 4), barra_piso(A[0], B[0], 4)]
    for i in range(N - 1):
        partes.append(barra_piso(A[i], B[i+1], 3) if i % 2 == 0 else barra_piso(B[i], A[i+1], 3))
    cuerpo = Manifold.batch_boolean(partes, OpType.Add)
    base = hexprism(0, -RB, RB + HOLG / C30, -1, 45)
    vecino = hexprism(134 if dx < 0 else -134, -RB, RB + HOLG / C30, -1, 45)
    return cuerpo - base - vecino

def pin_5mm():
    # cabeza 10x2 | ranura 5.8 x 5.5 | base 4.8 x 2.8 (2.3 recto + 0.5 chaflán) para hoyo de 5 mm x 3 mm
    cab = Manifold.cylinder(2, 5, 5, 64)
    ran = Manifold.cylinder(5.5, 2.9, 2.9, 64).translate((0, 0, 2))
    base = Manifold.cylinder(2.3, 2.4, 2.4, 64).translate((0, 0, 7.5)) + Manifold.cylinder(0.5, 2.4, 1.9, 64).translate((0, 0, 9.8))
    pin = (cab + ran + base).rotate((90, 0, 0)).translate((0, 0, 5))
    return pin - Manifold.cube((30, 40, 1)).translate((-15, -20, -0.5))   # plano de 0.5 mm para la cama

def guardar(man, nombre):
    m = man.to_mesh(); t = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts)
    t.merge_vertices(digits_vertex=4); t.update_faces(t.nondegenerate_faces()); t.remove_unreferenced_vertices()
    trimesh.repair.fix_normals(t); trimesh.repair.fill_holes(t); t.export(nombre)
    print(nombre, t.is_watertight, (t.bounds[1]-t.bounds[0]).round(1), round(t.volume/1000, 1), "cm3")

if __name__ == "__main__":
    import os; os.makedirs("out", exist_ok=True)
    for nombre, dx, Lm, Ln in [("A_ID0_ID2", -132.5, 30, 55), ("B_ID1_ID3", 65.5, 55, 45)]:
        guardar(soporte(dx, Lm, Ln), f"out/soporte_{nombre}.stl")
    guardar(pin_5mm(), "out/pin_5mm.stl")
