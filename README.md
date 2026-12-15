[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/tanakatsu33/crack128-big-numbers/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/tanakatsu33/crack128-big-numbers/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Bounty: https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb

# crack128-big-numbers

A fast prime factoriser written in pure Python 3.13 with only the standard library. It factors up to 128 integers in the range 2 ≤ X < 2^62.

Run it as `python3 -P -s main.py`. It reads the single file in `/input` and writes `<name>.out` to `/output`. Each output line holds the prime factors of one input number, with multiplicity, in non-decreasing order.

## How it works

1. **Startup and I/O.** The only imports are `os.listdir` and `math.gcd`/`isqrt`; `itertools` is loaded lazily, and only if p−1 is needed. The program reads the whole input at once and writes the whole output at once. Repeated inputs are memoised.
2. **Small-factor screen.** Each number gets a single `gcd` against the product of all 168 primes below 1000. Trial division runs only when that gcd is greater than 1, and only for the primes that divide the gcd.
3. **Small leftover.** If the leftover is below 10^6 = 1000², it has no factor below 1000, so it must be prime.
4. **Perfect squares.** A check with `isqrt` catches exact squares, and the root's factors are added twice.
5. **Primality.** Miller-Rabin uses base sets that are proven deterministic for each range:
   - `{2, 7, 61}` below 4,759,123,141
   - `{2, 13, 23, 1662803}` below 1,122,004,669,633
   - the 7-base set `{2, 325, 9375, 28178, 450775, 9780504, 1795265022}`, valid for all n < 2^64, everywhere else

   Because of this, strong pseudoprimes and Carmichael numbers are classified correctly.
6. **Pollard p−1 pre-pass.** Composites are first tried with Pollard p−1:
   - Stage 1 (B1 = 2000) is a single C-level `pow(2, E, n)`.
   - Stage 2 (B2 = 50000) uses baby/giant steps with D = 210, costing about one mulmod per prime, with gcd checkpoints.

   This splits about half of the balanced 31×31-bit semiprimes in roughly 1.7 ms each, compared with about 30 ms for rho.
7. **Pollard rho.** Anything p−1 can't split goes to Pollard's rho with Brent's cycle detection:
   - The gcd is taken once every 128 steps, and the q-accumulator is reduced once per two steps.
   - If a batch overshoots, the search steps back one at a time; if that also fails, it restarts with a new constant.

   Both parts are factored recursively, and each number's factors are sorted at the end.
