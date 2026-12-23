---
title: "How QR Codes Work, Part 4: The Zigzag and Interleaving"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 4
tags: [qr-codes, error-correction]
summary: "QR data is read in a two-column zigzag that starts in the bottom-right corner. Bigger codes also shuffle their bytes across several blocks, so one scratch can't ruin a whole block."
---

After [Part 3](../qr-03-masking/), we have the unmasked data area: 208 bits in
a grid. To turn them into bytes, we need to know what order to read them in.

## The zigzag

QR codes don't store data in rows like text on a page. The bits follow a path
that's **two modules wide**:

1. Start in the **bottom-right corner**.
2. Go **up** the two right-most columns. In each row, read the right module,
   then the left one.
3. At the top, step two columns to the left and go **down**.
4. Keep snaking back and forth across the whole code.

The path skips every function pattern, so it winds around the finders, the
timing patterns, and the format information. It also skips the whole of
column 6, the vertical timing pattern, so the columns to the left of it pair
up differently.

Every 8 bits along the path make one **codeword** (a byte), with the first bit
as the most significant. Here's where all 26 codewords of our example end up:

![The zigzag path through a version 1 QR code. Data codewords 0 to 15 are green and error-correction codewords 16 to 25 are pink. Each is numbered, starting with codeword 0 in the bottom-right corner.](zigzag.svg)

Where nothing is in the way, a codeword is a neat 2 × 4 block, like codewords
0 to 7 in the bottom right. When the path runs into a function pattern, it
jumps over it and keeps going, so a codeword can be split in two. Codewords 15
and 18 are split by the horizontal timing pattern: half of each sits above
row 6 and half below.

The data codewords come first (0 to 15), then the error-correction codewords
(16 to 25). The decoder labels them **D0–D15** and **E0–E9**.

## Where our smudge landed

Now we can say exactly what the smudge damaged. It covers a 4 × 4 patch of
modules in rows 12 to 15, columns 17 to 20. From the map above, that patch
touches parts of **codewords 1, 2, 3, and 4**.

Only three of those are actually wrong, though: **D1, D3, and D4**. The
smudge turned modules light. A module that was already light is unharmed, and
every module codeword 2 has under the smudge happened to be light already.

When you decode a real code, of course, you don't have a map of the damage.
The scanner just reads bits. Error correction has to find the damaged
codewords on its own, and we'll watch it do that in
[Part 9](../qr-09-chien-search/).

## Leftover modules

Version 1 fits exactly 26 codewords. Some larger versions have a few
modules left over (3, 4, or 7) that don't make a whole byte. Those
**remainder bits** are filled with zeros and ignored.

## Interleaving

Our version 1 code uses one **block**: 16 data codewords protected by 10
error-correction codewords. Larger codes split their data into several blocks,
each with its own error-correction codewords.

For example, a version 5 code at level Q has four blocks:

| Block | Data codewords | ECC codewords |
|---|---:|---:|
| 1 | 15 | 18 |
| 2 | 15 | 18 |
| 3 | 16 | 18 |
| 4 | 16 | 18 |

The blocks aren't placed one after another. They're **interleaved**: the
first byte of block 1, then the first byte of block 2, then block 3, then
block 4, then the second byte of each block, and so on. When blocks 1 and 2
run out after 15 bytes, the last round only takes from blocks 3 and 4. The
error-correction codewords are interleaved the same way after all the data.

Why go to the trouble? Think about a scratch. Along the zigzag, it damages
several codewords **in a row**. Without interleaving, they'd all belong to
the same block, and that block might get more damage than it can repair.
With interleaving, those neighboring codewords belong to *different* blocks,
so each block only gets a little damage. Each block can fix up to 9 bad
codewords (half of its 18), so four blocks together can survive a scratch
across dozens of neighboring codewords.

## In the decoder

On the **3. Recover Data** tab:

- **Next Codeword** reads one codeword at a time, highlighting the modules it
  came from, so you can watch the zigzag build up.
- **Recover All** reads them all at once.
- **De-interleave Data** puts the blocks back in order. For our single-block
  example there's nothing to rearrange.

<!-- TODO: screenshot of Recover Data partway through Next Codeword -->

## What's next

We have 26 bytes. The first 16 hold the message, but not as plain text.
[Part 5](../qr-05-bitstream/) decodes the bitstream inside them, and shows
what the smudge does to the message if we don't fix it.
