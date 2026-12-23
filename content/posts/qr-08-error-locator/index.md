---
title: "How QR Codes Work, Part 8: The Error Locator"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 8
tags: [qr-codes, error-correction, math]
summary: "From ten syndromes, a decoder builds one small polynomial whose roots point at the damaged codewords. This part covers what that polynomial is and two classic ways to build it, Berlekamp–Massey and the Euclidean algorithm."
---

[Part 7](../qr-07-syndromes/) ended with ten non-zero syndromes:

```
S0=61 S1=D7 S2=2E S3=69 S4=BF S5=15 S6=2E S7=87 S8=23 S9=61
```

We know the code is damaged. To find **where**, Reed–Solomon builds a small
polynomial called the **error locator**. This part is about what it is and how
to build it. [Part 9](../qr-09-chien-search/) uses it to find the bad
codewords.

## Giving each position a number

First, each of the 26 codeword positions gets a label. Remember from
[Part 6](../qr-06-finite-fields/) that the codewords are the coefficients of a
polynomial, with D0 as the *x*²⁵ term and E9 as the constant. Each position is
labeled with α raised to that power:

| Codeword | Term | Label |
|---|---|---|
| D0 | *x*²⁵ | α²⁵ |
| D1 | *x*²⁴ | α²⁴ = `8F` |
| D2 | *x*²³ | α²³ |
| D3 | *x*²² | α²² = `EA` |
| D4 | *x*²¹ | α²¹ = `75` |
| … | … | … |
| E9 | *x*⁰ | α⁰ = `01` |

Each label is a different byte, so knowing the label tells you the position.
Our damaged codewords D1, D3, and D4 have the labels `8F`, `EA`, and `75`.
They're called the **error locations**.

## The error locator polynomial

Here's the trick. Suppose you knew the error locations. You could build this
polynomial, one factor for each error:

```
Λ(x) = (1 + 8F·x)(1 + EA·x)(1 + 75·x)
```

(Λ is the Greek capital lambda. Remember that in GF(256), + and − are the same
thing.)

This polynomial has two useful properties:

- **Its degree is the number of errors.** Three errors, three factors, so the
  highest power is *x*³.
- **Its roots point at the errors.** The first factor is zero when
  8F·*x* = 1, that is, when *x* is the inverse of `8F`. The same goes for the
  other two.

Multiplied out, our error locator is:

```
Λ(x) = C2·x³ + 29·x² + 10·x + 01
```

Of course, the decoder *doesn't* know the error locations. That's what it's
trying to find. The clever part of Reed–Solomon is that Λ(*x*) can be built
from **the syndromes alone**, and then its roots reveal the locations.

## Why the syndromes are enough

The connection is that Λ's coefficients describe a **pattern** in the
syndromes. With three errors, every syndrome from S3 on can be calculated
from the three before it, using Λ's coefficients:

```
S3 = 10·S2 + 29·S1 + C2·S0
   = 10·2E + 29·D7 + C2·61
   = DA ⊕ DE ⊕ 6D
   = 69   ✓
```

The same rule gives S4 from S1, S2, S3, and so on all the way to S9. With a
different set of errors you get a different rule, and the length of the rule
is the number of errors. So building Λ(*x*) means finding **the shortest rule
that generates the syndrome sequence**.

## Two ways to find the rule

There are two classic algorithms for this. They take different routes, but
they always end up with the same polynomial.

### Berlekamp–Massey

Berlekamp–Massey walks through the syndromes one at a time, keeping a
candidate rule. At each step it checks whether the current rule predicts the
next syndrome correctly. If it does, it moves on. If it doesn't, it adjusts
the rule, making it longer only when it has to. When it reaches the end, it
has the shortest rule that fits all ten. It's the algorithm most textbooks
teach.

### The extended Euclidean algorithm

The other approach is Euclid's algorithm, the same one used to find the
greatest common divisor of two numbers, but applied to polynomials. Start with
two polynomials: *x*¹⁰, and a syndrome polynomial with S0 to S9 as its
coefficients. Divide the first by the second, keep the remainder, and repeat
with the smaller pair, as with Euclid's algorithm for numbers. Along the way,
keep track of a running **multiplier polynomial**.

The algorithm stops as soon as the remainder's degree drops below half the
number of error-correction codewords, so below 5 for us. For our example that
takes three rounds:

| Round | Remainder degree | Multiplier |
|---:|---:|---|
| 1 | 8 | `57·x + D7` |
| 2 | 7 | `B4·x² + 04·x + 81` |
| 3 | 2 | `CB·x³ + 6F·x² + F6·x + E5` |

Scale the last multiplier so that its constant term is `01`, and it **is** the
error locator, `C2·x³ + 29·x² + 10·x + 01`. The last remainder, scaled the
same way, is a second polynomial called the **error evaluator**,
`2D·x² + 89·x + 61`. We'll need it in [Part 10](../qr-10-forney/) to work out
the correct values.

My decoder uses the Euclidean version. Its Reed–Solomon code is adapted from
ZXing, and ZXing uses the Euclidean algorithm because it produces both
polynomials at once. I checked the example with Berlekamp–Massey as well, and
it produces the same Λ(*x*).

## In the decoder

On the **4. Error Correction** tab, **Find Error Locations** builds the error
locator for each block, then runs the search from [Part 9](../qr-09-chien-search/)
to find its roots.

<!-- TODO: screenshot of the Error Correction tab after Find Error Locations -->

## Try it yourself

Check the rule for S4: compute 10·S3 + 29·S2 + C2·S1 using the multiplication
table method from Part 6. You should get `BF`.

## What's next

We have Λ(*x*), and its degree says there are **3 errors**. Next, we find its
roots, and with them, which codewords are damaged. That's
[Part 9](../qr-09-chien-search/).
