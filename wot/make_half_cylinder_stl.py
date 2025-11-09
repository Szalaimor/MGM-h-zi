import math

R = 2.0      # sugár (m)
L = 0.5      # magasság / henger hossza (m) a Z tengely mentén
N = 48       # szegmensek száma a félíven (minél több, annál simább)

z0 = -L/2.0
z1 =  L/2.0

def tri(f, a, b, c, n=(0,0,0)):
    f.write(f"  facet normal {n[0]} {n[1]} {n[2]}\n")
    f.write("    outer loop\n")
    f.write(f"      vertex {a[0]} {a[1]} {a[2]}\n")
    f.write(f"      vertex {b[0]} {b[1]} {b[2]}\n")
    f.write(f"      vertex {c[0]} {c[1]} {c[2]}\n")
    f.write("    endloop\n")
    f.write("  endfacet\n")

with open("half_cyl_r2_h0_5.stl", "w") as f:
    f.write("solid half_cyl\n")

    # Görbült palást (félkör ív mentén)
    for i in range(N):
        t0 = math.pi * i / N
        t1 = math.pi * (i + 1) / N
        x0, y0 = R*math.cos(t0), R*math.sin(t0)
        x1, y1 = R*math.cos(t1), R*math.sin(t1)

        # két háromszög a szegmens oldalfalára
        tri(f, (x0,y0,z0), (x1,y1,z0), (x1,y1,z1))
        tri(f, (x0,y0,z0), (x1,y1,z1), (x0,y0,z1))

    # Alsó zárólap (z = z0) — félkorong ventilátor triangulációval
    for i in range(N):
        t0 = math.pi * i / N
        t1 = math.pi * (i + 1) / N
        tri(f, (0,0,z0), (R*math.cos(t1), R*math.sin(t1), z0), (R*math.cos(t0), R*math.sin(t0), z0))

    # Felső zárólap (z = z1) — ellenkező orientáció
    for i in range(N):
        t0 = math.pi * i / N
        t1 = math.pi * (i + 1) / N
        tri(f, (0,0,z1), (R*math.cos(t0), R*math.sin(t0), z1), (R*math.cos(t1), R*math.sin(t1), z1))

    # Vágott sík (átmérő síkja, y=0) — téglalap két háromszöggel
    p0 = ( R, 0, z0)
    p1 = (-R, 0, z0)
    p2 = (-R, 0, z1)
    p3 = ( R, 0, z1)
    tri(f, p0, p1, p2)
    tri(f, p0, p2, p3)

    f.write("endsolid half_cyl\n")

print("OK → half_cyl_r2_h0_5.stl")