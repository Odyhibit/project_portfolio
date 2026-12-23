---
title: "How QR Codes Work, Part 3: Masking"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 3
tags: [qr-codes]
summary: "Before a QR code is printed, its data is deliberately scrambled with one of eight simple patterns. This part shows why, and how a scanner undoes it."
---

In [Part 2](../qr-02-format-information/) we read the format information and
learned that our example uses **mask 2**. This part explains what that means.

## The problem masks solve

Data can come out in any pattern of bits. Some patterns are bad news for a
scanner:

- **Big solid areas** of dark or light make it hard to count modules, since
  there's no edge to measure from.
- **Something that looks like a finder pattern** in the middle of the data
  can confuse the scanner about where the corners are.
- **Lopsided codes**, mostly dark or mostly light, are harder to threshold
  correctly in a photo.

The encoder can't change the data, so it changes how the data looks. It
**XORs** the data area with a simple repeating pattern called a **mask**. Every
module where the mask is dark gets flipped. Everywhere else stays the same.

## The eight masks

There are eight masks, numbered 0 to 7. Each one is a rule that says, for the
module at row *i* and column *j* (counting from 0), whether to flip it:

| Mask | Flip the module when… |
|---|---|
| 0 | (*i* + *j*) is even |
| 1 | *i* is even |
| 2 | *j* is a multiple of 3 |
| 3 | (*i* + *j*) is a multiple of 3 |
| 4 | (⌊*i*/2⌋ + ⌊*j*/3⌋) is even |
| 5 | (*i*·*j* mod 2) + (*i*·*j* mod 3) = 0 |
| 6 | ((*i*·*j* mod 2) + (*i*·*j* mod 3)) is even |
| 7 | ((*i* + *j*) mod 2 + (*i*·*j* mod 3)) is even |

Mask 0 is a checkerboard, mask 1 is horizontal stripes, and mask 2 is
vertical stripes on every third column. The rest make more complicated
patterns.

The mask only covers the **data and error-correction modules**. The finder
patterns, timing patterns, and format information are never masked. The
scanner has to read those before it knows which mask was used.

## Applying mask 2 to our example

Here's the data area of our `HELLO WORLD` code before masking, the mask, and
the result:

![Three grids: the data before masking, mask 2 as vertical stripes on every third column, and the XOR of the two, which is the final code. Function patterns are grayed out.](masking.svg)

Look at the middle grid. Mask 2 is dark in columns 0, 3, 9, 12, 15, and 18,
but only inside the data area. (Column 6 is the timing pattern, so it's
skipped.) Wherever a stripe crosses the data, that module's color is flipped.

I picked mask 2 for this example because its stripes are easy to see. A real
encoder tries **all eight masks** and scores each result with four penalty
rules from the standard:

1. Runs of five or more modules of the same color in a row or column.
2. 2 × 2 blocks of a single color.
3. Patterns that look like a finder pattern.
4. How far the code is from half dark, half light.

It keeps the mask with the lowest score, then writes that mask's number into
the format information.

## Removing the mask

XOR has a useful property: doing it twice undoes it. Flip a module, flip it
again, and it's back where it started. So the scanner removes the mask by
applying **the same mask again**:

```
original data ⊕ mask = what's printed
what's printed ⊕ mask = original data
```

That's why the mask number has to be in the format information: the scanner
needs to know which pattern to apply.

## In the decoder

On the **3. Recover Data** tab, **Unmask Data** animates this step. The mask
slides across the code, and you can see which modules get flipped back.

<!-- TODO: screenshot or short GIF of the Unmask Data animation -->

The smudge doesn't change this step. The scanner unmasks whatever it sees,
so a module that was read wrong is still wrong after unmasking. We'll deal
with those in the error-correction parts.

## What's next

The data is unmasked, but it's still just a grid of bits.
[Part 4](../qr-04-zigzag-and-interleaving/) shows the order those bits are
read in, and how they're grouped into bytes.
