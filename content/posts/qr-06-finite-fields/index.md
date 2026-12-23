---
title: "How QR Codes Work, Part 6: Arithmetic on Bytes"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 6
tags: [qr-codes, error-correction, math]
summary: "Reed–Solomon error correction does algebra on bytes. That needs a kind of arithmetic where every answer is still a byte and division always works. Here's just enough of it to follow the rest of the series."
---

At the end of [Part 5](../qr-05-bitstream/), our smudged code read
`0BL DJWO` instead of `HELLO WORLD`. The 10 error-correction codewords can
fix that, using **Reed–Solomon** error correction. Reed–Solomon works by
doing algebra on bytes: adding them, multiplying them, solving equations.

Normal arithmetic doesn't work for that. 200 + 100 = 300, which doesn't fit
in a byte, and 7 ÷ 2 isn't a whole number. So Reed–Solomon uses a different
arithmetic, called a **finite field** or **Galois field**, written GF(256).
It has exactly 256 values, 0 to 255: one for every byte. Every addition,
subtraction, multiplication, and division (except by zero) gives another
value from 0 to 255.

You don't need to know why it works to follow the rest of the series. You do
need to know the rules.

## Adding is XOR

In GF(256), adding two bytes means XORing their bits. There's no carrying:

```
  01011011   (0x5B)
⊕ 01000000   (0x40)
= 00011011   (0x1B)
```

Those two numbers aren't random. `5B` is what codeword D1 *should* be, and
`40` is what the smudge turned it into. Their sum, `1B`, is the **error**: the
exact bits that were flipped. Keep `1B` in mind; error correction will find it
for us in [Part 10](../qr-10-forney/).

XOR has two odd consequences:

- **Any value plus itself is zero.** `5B ⊕ 5B = 00`.
- **Subtracting is the same as adding.** Since *a* + *a* = 0, adding *a* also
  undoes adding *a*. So there are no negative numbers, and minus signs in
  formulas can be read as plus.

That's how we'll fix the damage: once we know the error, we add it back.
`40 ⊕ 1B = 5B`.

## Multiplying with powers of 2

Multiplication is defined in a way that sounds strange, but it's easy to
compute. Start with 1 and keep doubling:

```
1, 2, 4, 8, 16, 32, 64, 128, ...
```

Doubling is a left shift. The next step would be 256, which doesn't fit. So
whenever the result reaches 256 or more, XOR it with a fixed number, **285**
(`0x11D`, set by the QR standard):

```
256 ⊕ 285 = 29
then 58, 116, 232,
464 ⊕ 285 = 205
then 135, 19, 38, ...
```

Keep going, and this sequence visits **every non-zero byte exactly once**
before it gets back to 1, after 255 steps. Reed–Solomon texts call the number
2 **α** (alpha), and write the sequence as powers of α:

| Power | α⁰ | α¹ | α² | … | α⁷ | α⁸ | α⁹ | α¹⁰ | … | α²⁵⁴ |
|---|---|---|---|---|---|---|---|---|---|---|
| Value | 1 | 2 | 4 | … | 128 | 29 | 58 | 116 | … | 142 |

Since every non-zero byte is some power of α, you can multiply two bytes by
**adding their powers**, the same way logarithms work with normal numbers:

```
3 = α²⁵        7 = α¹⁹⁸
3 × 7 = α²⁵⁺¹⁹⁸ = α²²³ = 9
```

Powers wrap around after 255, because α²⁵⁵ is back to 1. So whenever the
power goes over 254, subtract 255.

Decoders build two lookup tables once, power → value and value → power, and
then every multiplication is two lookups and an addition.

## Dividing

Division is multiplication backwards: subtract the powers.

```
9 ÷ 3 = α²²³⁻²⁵ = α¹⁹⁸ = 7
```

Every non-zero byte has an **inverse**, a byte you can multiply it by to get
1. The inverse of α*ᵏ* is α²⁵⁵⁻*ᵏ*. For example, the inverse of 2 (α¹) is
α²⁵⁴ = 142, and 2 × 142 = 1. That's the reason for this whole system: in
GF(256), division always works.

## Bytes as polynomials

There's one more idea. A list of bytes can be treated as the **coefficients of
a polynomial**. Our 26 codewords become a polynomial with 26 terms:

```
C(x) = 20·x²⁵ + 5B·x²⁴ + 0B·x²³ + ... + 5D·x¹ + 17
```

The first codeword is the highest power, and the last is the constant. All of
the coefficients are bytes, and all of the arithmetic is GF(256) arithmetic.

That's what Reed–Solomon works with. It treats a block of codewords as one
polynomial, and it can tell when something has changed by evaluating that
polynomial at particular values. That's [Part 7](../qr-07-syndromes/).

## Quick reference

| Operation | Rule |
|---|---|
| *a* + *b* | XOR |
| *a* − *b* | also XOR |
| *a* × *b* | add the powers of α (wrap at 255) |
| *a* ÷ *b* | subtract the powers of α |
| anything × 0 | 0 |
