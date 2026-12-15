from os import listdir
from math import gcd, isqrt


def _sieve(limit):
    """bytearray s with s[i] == 1 iff i is prime, for 0 <= i <= limit."""
    s = bytearray([1]) * (limit + 1)
    s[0] = s[1] = 0
    for i in range(2, isqrt(limit) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, limit + 1, i)))
    return s


_S = _sieve(1000)
PRIMES = [i for i in range(1000) if _S[i]]
PROD = 1
for _p in PRIMES:
    PROD *= _p

# Deterministic Miller-Rabin base sets, each proven for n below its bound.
B_A = (2, 7, 61)                                           # n < 4,759,123,141
B_B = (2, 13, 23, 1662803)                                 # n < 1,122,004,669,633
B_C = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)   # n < 2^64


def is_prime(n):
    # Caller guarantees: n has no prime factor < 1000 and n >= 10^6 (so odd).
    if n < 4759123141:
        bases = B_A
    elif n < 1122004669633:
        bases = B_B
    else:
        bases = B_C
    m = n - 1
    s = (m & -m).bit_length() - 1
    d = m >> s
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == m:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == m:
                break
        else:
            return False
    return True


# ---- Pollard p-1 (stage 1: one C-level pow; stage 2: baby/giant steps) ----
PM1_B1 = 2000
PM1_B2 = 50000
PM1_D = 210
_pm1 = None


def _pm1_setup():
    from itertools import compress
    s = _sieve(PM1_B2)
    E = 1
    for p in compress(range(PM1_B1 + 1), s):
        pk = p
        while pk * p <= PM1_B1:
            pk *= p
        E *= pk
    D = PM1_D
    K0 = PM1_B1 // D + 1
    K1 = PM1_B2 // D + 1
    sched = [[] for _ in range(K1 - K0 + 1)]
    for q in compress(range(PM1_B1 + 1, PM1_B2 + 1), s[PM1_B1 + 1:]):
        K = q // D + 1
        sched[K - K0].append(K * D - q)  # x^q == 1  <=>  x^(K*D) == x^(K*D-q)
    chunks = [sched[i:i + 32] for i in range(0, len(sched), 32)]
    return E, K0, chunks


def pm1(n):
    """Return a nontrivial divisor of n, or 0 on failure."""
    global _pm1
    if _pm1 is None:
        _pm1 = _pm1_setup()
    E, K0, chunks = _pm1
    x = pow(2, E, n)
    g = gcd(x - 1, n)
    if g != 1:
        return g if g != n else 0
    D = PM1_D
    x2 = x * x % n
    T = [0] * D
    t = T[1] = x
    for j in range(3, D, 2):
        t = t * x2 % n
        T[j] = t
    xD = T[D - 1] * x % n
    G = pow(xD, K0 - 1, n)      # advanced to x^(K*D) before each giant step K
    for chunk in chunks:
        G0 = G
        acc = 1
        for js in chunk:
            G = G * xD % n
            for j in js:
                acc = acc * (G - T[j]) % n
        g = gcd(acc, n)
        if g == 1:
            continue
        if g != n:
            return g
        # Both prime factors appeared in this chunk: replay it one prime at a time.
        G = G0
        for js in chunk:
            G = G * xD % n
            for j in js:
                g = gcd(G - T[j], n)
                if g != 1:
                    return g if g != n else 0
        return 0
    return 0


def rho(n):
    """Pollard rho, Brent cycle detection, gcd batched every 128 steps."""
    c = 1
    while True:
        y = 2
        q = 1
        r = 128
        g = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r:
                ys = y
                for _ in range(64):
                    y = (y * y + c) % n
                    z = (y * y + c) % n
                    q = q * (x - y) * (x - z) % n
                    y = z
                g = gcd(q, n)
                if g != 1:
                    break
                k += 128
            r <<= 1
        if g == n:
            # The batch overshot: step back one at a time from its start.
            y = ys
            while True:
                y = (y * y + c) % n
                g = gcd(x - y, n)
                if g != 1:
                    break
        if g != n:
            return g
        c += 1


def factor(n, out):
    # n has no prime factor < 1000, hence any n < 1000^2 is 1 or prime.
    if n < 1000000:
        if n > 1:
            out.append(n)
        return
    r = isqrt(n)
    if r * r == n:
        f = []
        factor(r, f)
        out += f
        out += f
        return
    if is_prime(n):
        out.append(n)
        return
    d = pm1(n) or rho(n)
    factor(d, out)
    factor(n // d, out)


def main():
    name = listdir('/input')[0]
    with open('/input/' + name) as fh:
        data = fh.read().split()
    k = int(data[0])
    cache = {}
    res = []
    for tok in data[1:k + 1]:
        s = cache.get(tok)
        if s is None:
            x = int(tok)
            out = []
            g = gcd(x, PROD)
            if g > 1:
                for p in PRIMES:
                    if g % p == 0:
                        x //= p
                        out.append(p)
                        while x % p == 0:
                            x //= p
                            out.append(p)
                        g //= p
                        if g == 1:
                            break
            factor(x, out)
            out.sort()
            s = ' '.join(map(str, out))
            cache[tok] = s
        res.append(s)
    base = name[:-3] if name.endswith('.in') else name
    with open('/output/' + base + '.out', 'w') as fh:
        fh.write('\n'.join(res) + '\n')


main()
