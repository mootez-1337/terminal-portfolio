import json

d = json.load(open("chal.json"))
n = int(d["n"], 16)
e = d["e"]
c1 = int(d["c1"], 16)
c2 = int(d["c2"], 16)
pad = int(d["pad_hex"], 16)
padlen = len(d["pad_hex"]) // 2
shift = pow(256, padlen, n)  # multiplier a such that m2 = a*m1 + pad  (mod n)
assert e == 3

# Polynomials mod n represented as coefficient lists, highest degree first.
def polymod(a, b, n):
    # reduce a mod b (polynomials over Z_n), b must have invertible leading coeff
    a = a[:]
    while len(a) >= len(b):
        if a[0] == 0:
            a.pop(0)
            continue
        lc_inv = pow(b[0], -1, n)
        factor = (a[0] * lc_inv) % n
        deg_diff = len(a) - len(b)
        for i in range(len(b)):
            a[i] = (a[i] - factor * b[i]) % n
        a.pop(0)
    # strip leading zeros
    while a and a[0] == 0:
        a.pop(0)
    return a if a else [0]

def polygcd(a, b, n):
    a = a[:]; b = b[:]
    while not (len(b) == 1 and b[0] == 0):
        a, b = b, polymod(a, b, n)
    return a

# f1(x) = x^3 - c1   -> coeffs [1,0,0,-c1]
f1 = [1, 0, 0, (-c1) % n]

# m2 = shift*x + pad ; f2(x) = (shift*x+pad)^3 - c2
a = shift % n
bcoef = pad % n
# expand (a*x+b)^3 = a^3 x^3 + 3a^2 b x^2 + 3 a b^2 x + b^3
c3_ = pow(a,3,n)
c2_ = (3*pow(a,2,n)*bcoef) % n
c1_ = (3*a*pow(bcoef,2,n)) % n
c0_ = pow(bcoef,3,n)
f2 = [c3_, c2_, c1_, (c0_ - c2) % n]

g = polygcd(f1, f2, n)
print("gcd degree", len(g)-1, "coeffs:", g)

if len(g) == 2:
    # g = [lc, const] -> root = -const/lc
    lc, const = g
    root = (-const * pow(lc, -1, n)) % n
    print("m1 =", hex(root))
    nbytes = (root.bit_length() + 7)//8
    msg = root.to_bytes(nbytes, "big")
    print(msg)
else:
    print("gcd not linear, need different normalization")
