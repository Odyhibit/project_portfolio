---
title: "How QR Codes Work, Part 7: Syndromes"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 7
tags: [qr-codes, error-correction, math]
summary: "Ten quick checks tell a scanner whether a QR code is damaged. If any of them is not zero, something is wrong, and the ten results hold everything needed to fix it."
---

[Part 6](../qr-06-finite-fields/) gave us byte arithmetic and a way to see 26
codewords as one polynomial. Now we can ask the first error-correction
question: **is anything wrong?**

## How the error-correction codewords are made

When the encoder builds a QR code, it doesn't pick the 10 error-correction
codewords at random. It picks them so that the whole 26-byte polynomial has a
special property: it equals **zero** when you plug in any of these 10 values:

```
α⁰, α¹, α², α³, α⁴, α⁵, α⁶, α⁷, α⁸, α⁹
(1, 2, 4, 8, 16, 32, 64, 128, 29, 58)
```

The encoder does this with polynomial division. It builds a **generator
polynomial** that equals zero at exactly those 10 values:

```
g(x) = (x − α⁰)(x − α¹)(x − α²) ··· (x − α⁹)
```

It then divides the data by *g*(*x*) and uses the **remainder** as the
error-correction codewords. Attaching the remainder makes the whole codeword a
multiple of *g*(*x*), and any multiple of *g*(*x*) equals zero wherever
*g*(*x*) does.

You don't need to follow the division. The important part is the promise:
**an undamaged codeword evaluates to zero at α⁰ through α⁹.**

## Checking the promise

So the scanner takes the 26 codewords it read, treats them as a polynomial,
and evaluates it at those 10 values. The 10 results are called
**syndromes**, S0 to S9.

For the clean example, all 10 are zero:

```
S0=00 S1=00 S2=00 S3=00 S4=00 S5=00 S6=00 S7=00 S8=00 S9=00
```

That's the fast path in every QR scanner. All zeros means the code is
undamaged (or so badly damaged that it happens to look like a different
valid code, which is very unlikely). The scanner can skip the rest of error
correction.

For the smudged example, they aren't:

```
S0=61 S1=D7 S2=2E S3=69 S4=BF S5=15 S6=2E S7=87 S8=23 S9=61
```

Something is wrong. The syndromes don't tell us *what* directly, but they
contain everything needed to work it out.

## Syndromes only see the errors

Here's the key idea. Think of what the scanner read as the correct codeword
plus an error:

```
what we read = correct codeword + errors
```

In our example, the "errors" are a polynomial that's zero everywhere except at
D1, D3, and D4. The correct codeword part evaluates to zero at α⁰ through α⁹:
that's the promise. So the syndromes depend **only on the errors**, not on the
message at all. Two different messages with the same smudge in the same place
would give exactly the same syndromes.

You can check this with S0. Evaluating at α⁰ = 1 just adds up all the
coefficients, and adding is XOR. All the correct bytes cancel out, leaving the
XOR of the three errors:

```
S0 = 1B ⊕ 02 ⊕ 78 = 61
```

Those are the errors in D1, D3, and D4. We don't know them yet (we'll find
them in [Part 10](../qr-10-forney/)), but they already add up to S0.

![The smudged code with the three damaged codewords, D1, D3 and D4, highlighted](damage.svg)

## Why "half"

Each error has two unknowns: **where** it is, and **what** it is. Ten
syndromes give us ten equations. Ten equations can solve for ten unknowns,
which is five errors. That's why a block with 10 error-correction codewords
can fix **up to 5** damaged codewords, half its number.

Our smudge damaged 3 codewords. That's within the limit, so this code can be
repaired.

If the scanner somehow knew *where* the errors were (say, a part of the image
that's clearly missing), each one would have only one unknown, and the same
10 syndromes could fix up to 10. Those are called **erasures**. Most QR
scanners don't use them.

## In the decoder

On the **4. Error Correction** tab, **Calculate Syndromes** shows S0 to S9 for
each block. Zero syndromes are shown in one color and non-zero ones in
another, so a damaged block stands out right away.

<!-- TODO: screenshot of Calculate Syndromes for the smudged example -->

## What's next

We know something is wrong. The next question is **where**. That takes two
steps: building a polynomial whose roots point at the errors
([Part 8](../qr-08-error-locator/)), then finding those roots
([Part 9](../qr-09-chien-search/)).
