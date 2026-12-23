---
title: "How QR Codes Work, Part 2: Format Information"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 2
tags: [qr-codes, error-correction]
summary: "Fifteen bits beside the finder patterns tell a scanner how to read everything else. They're stored twice and protected by their own error-correcting code."
---

In [Part 1](../qr-01-anatomy/) we mapped out the grid. The scanner knows which
modules are data, but it can't read them yet. It needs to know two things
first:

1. **How much error correction** the code uses. That decides how the data is
   split up and how much damage can be repaired.
2. **Which mask** was applied. The data modules have been deliberately
   scrambled, and the scanner has to undo that ([Part 3](../qr-03-masking/)).

Both answers are in the **format information**: 15 bits stored right next to
the finder patterns.

## What the 15 bits hold

| Bits | Meaning |
|---|---|
| 2 bits | Error-correction level |
| 3 bits | Mask pattern (0–7) |
| 10 bits | Error correction for the 5 bits above |

The four error-correction levels have these codes. They aren't in alphabetical
order, which is just how the standard defines them:

| Level | Bits | Roughly how much can be recovered |
|---|---|---|
| L | `01` | 7% |
| M | `00` | 15% |
| Q | `11` | 25% |
| H | `10` | 30% |

Our example uses level **M** and mask **2**, so the first 5 bits are:

```
00 010
```

## Protecting the format bits

If the format information is wrong, *nothing* else can be read. So these 5
bits get error correction of their own. A **BCH code** adds 10 check bits,
calculated from the 5 data bits. For our example:

```
data   ECC
00010  1001101110
```

There are only 32 possible 5-bit values (4 levels × 8 masks), so there are
only 32 valid 15-bit format strings. They're chosen so that any two of them
differ in at least 7 bit positions. If a scanner reads a string that isn't
one of the 32, it picks the closest valid one. A copy with up to 3 wrong
bits still comes out right.

## The XOR step

There's one more step before the bits are placed. All 15 bits are XORed with a
fixed pattern, which flips every bit where the pattern has a 1:

```
  000101001101110   format bits + ECC
⊕ 101010000010010   fixed pattern from the standard
= 101111001111100   what's actually stored
```

Why bother? Without it, level M with mask 0 would be `00 000` plus ten zero
check bits: fifteen light modules in a row. An all-light strip looks like
there's nothing there. The XOR makes sure every valid format string has some
dark modules in it.

## Stored twice

The 15 bits are stored in **two places**, so a single scratch or sticker can't
destroy both:

![The format information modules, numbered 1 to 15 in reading order and colored by field: error-correction level, mask, and check bits. Copy 1 wraps around the top-left finder. Copy 2 is split between the bottom-left and top-right finders.](format.svg)

The numbers show the reading order, and the colors show the three fields: bits
1–2 are the error-correction level, 3–5 are the mask, and 6–15 are the check
bits.

- **Copy 1** wraps around the top-left finder pattern, skipping the timing
  pattern where it crosses.
- **Copy 2** is split in two: bits 1 to 7 run up column 8 beside the
  bottom-left finder, and bits 8 to 15 run along row 8 beside the top-right
  finder.

Above copy 2's lower half is the **dark module** from Part 1.

## In the decoder

On the **2. Mark Components** tab, **Mark Format Info** highlights both copies.
The decoder reads both, corrects each one, and shows the error-correction
level and mask it found. A legend shows which module patterns mean which
level and mask. If both copies are too damaged to read, you can pick the level
and mask by hand, and every later step uses your choice.

<!-- TODO: screenshot of the Mark Components tab with the format information highlighted -->

For our smudged example, the format information isn't damaged. The smudge is
on the other side of the code. The decoder reads **level M, mask 2**.

## Try it yourself

Read the copy 1 bits off the image above, from bit 1 to bit 15. XOR them with
`101010000010010`. The first 5 bits of the result should be `00010`:
level M, mask 2.

## What's next

We know the mask is number 2. [Part 3](../qr-03-masking/) explains what a mask
is, why QR codes use one, and how to remove it.
