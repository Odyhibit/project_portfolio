---
title: "How QR Codes Work, Part 9: Chien Search"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 9
tags: [qr-codes, error-correction, math]
summary: "The error locator's roots point at the damaged codewords. There are only 255 places a root could be, so the decoder simply tries them all."
---

[Part 8](../qr-08-error-locator/) built the error locator for our smudged code:

```
Λ(x) = C2·x³ + 29·x² + 10·x + 01
```

Its degree says there are **3 errors**, and its roots point at them. Now we
need to find those roots.

## Just try everything

With ordinary numbers, finding the roots of a polynomial is hard. There are
formulas for degree 2, messy ones for degrees 3 and 4, and none at all beyond
that.

In GF(256), it's easy, because there are only 255 non-zero values. A root has
to be one of them, so the decoder tries **every one**, from `01` to `FF`, and
writes down the ones where Λ(*x*) = 0.

This brute-force search is called a **Chien search**, after Robert Chien. Its
real contribution was a fast way to do it in hardware: each term can be
updated from the previous try with a single multiplication, instead of
evaluating the polynomial from scratch every time. The result is the same
either way, and my decoder just evaluates the polynomial directly.

For our example, 252 of the 255 tries give a non-zero answer. Three give zero:

```
Λ(F3) = 00
Λ(F5) = 00
Λ(FB) = 00
```

## From roots to positions

Each root is the **inverse** of an error location. That comes straight from
how Λ(*x*) was built: each factor (1 + *X*·*x*) is zero when *x* is the
inverse of *X*. Take each root's inverse, find which power of α it is, and
that power is the codeword's term in the polynomial from Part 8:

| Root found | Inverse (error location) | As a power of α | Codeword |
|---|---|---|---|
| `F3` | `EA` | α²² | 25 − 22 = 3 → **D3** |
| `F5` | `8F` | α²⁴ | 25 − 24 = 1 → **D1** |
| `FB` | `75` | α²¹ | 25 − 21 = 4 → **D4** |

The last step converts the power into a position. D0 is the *x*²⁵ term, so
the codeword with power *k* is number 25 − *k*.

**D1, D3, and D4.** Those are exactly the three codewords the smudge damaged
in [Part 4](../qr-04-zigzag-and-interleaving/), and the decoder found them
using nothing but the 26 bytes it read.

![The smudged code with the three damaged codewords, D1, D3 and D4, highlighted](damage.svg)

## A detail: the order

The roots come out in the order they're tried, and that has nothing to do
with where the codewords are. Here the search found D3 first, then D1, then
D4. My decoder sorts them into codeword order before showing them. Early on it
didn't, and the results looked scrambled even though they were correct.

## A safety check

The number of roots must match the degree of Λ(*x*). Our locator has degree 3,
and we found 3 roots, so everything is consistent.

If a block has more errors than it can fix (more than 5 in our case),
Reed–Solomon can't build the right locator. Usually the polynomial it builds
has fewer roots than its degree, and the decoder knows the block can't be
repaired and says so. That's much better than "correcting" the wrong
codewords.

## In the decoder

On the **4. Error Correction** tab, **Find Error Locations** runs the locator
and this search for each block, then lists the error positions, for our
example "3 error(s) at positions: [D1, D3, D4]". The damaged codewords are
also outlined in yellow in the codeword list.

<!-- TODO: screenshot of Find Error Locations with the yellow outlines on the code -->

## What's next

We know **where** the errors are. The last question is **what** the correct
bytes should be. That's the Forney algorithm, in
[Part 10](../qr-10-forney/).
