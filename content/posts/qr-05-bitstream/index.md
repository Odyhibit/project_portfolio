---
title: "How QR Codes Work, Part 5: The Bitstream"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 5
tags: [qr-codes]
summary: "Inside the data codewords is a small bitstream: a mode, a character count, the characters themselves, and padding. This part decodes HELLO WORLD bit by bit, then shows what the smudge does to it."
---

[Part 4](../qr-04-zigzag-and-interleaving/) gave us 16 data codewords. Here
they are from the clean example, in hex, which is how the decoder shows them:

```
20 5B 0B 78 D1 72 DC 4D 43 40 EC 11 EC 11 EC 11
```

They aren't ASCII text. They're a **bitstream**, and the fields don't line up
with byte boundaries, so the first step is to write them out as bits:

```
00100000 01011011 00001011 01111000 11010001 01110010 11011100 01001101 01000011 01000000 ...
```

## Field 1: the mode

The first 4 bits say how the text is encoded:

| Bits | Mode | Characters | How they're packed |
|---|---|---|---|
| `0001` | Numeric | 0–9 | 3 digits in 10 bits |
| `0010` | Alphanumeric | 0–9, A–Z, space, `$ % * + - . / :` | 2 characters in 11 bits |
| `0100` | Byte | Any byte | 8 bits each |
| `1000` | Kanji | Japanese characters | 13 bits each |

Ours starts with `0010`: **alphanumeric**. That mode only has 45 characters
and no lowercase letters, which is why QR codes often hold URLs in capitals.

There's also an **ECI** header, `0111`, which can come before the mode. It
says which character set the bytes use, for example UTF-8. If you need
characters outside Latin-1, that's how a QR code says so.

## Field 2: the character count

Next comes how many characters follow. Its length depends on the mode and
the code's version. For alphanumeric in versions 1 to 9 it's 9 bits:

```
000001011 = 11
```

`HELLO WORLD` is 11 characters, counting the space.

## Field 3: the characters

Alphanumeric mode gives each character a number: 0–9 are themselves, A is
10, B is 11, and so on up to Z = 35, then space = 36 and the symbols after it.
Characters are packed **in pairs**: the first is multiplied by 45, the second
is added, and the result fits in 11 bits. An odd character left at the end
gets 6 bits of its own.

| Pair | Calculation | Value | Bits |
|---|---|---:|---|
| `HE` | 17 × 45 + 14 | 779 | `01100001011` |
| `LL` | 21 × 45 + 21 | 966 | `01111000110` |
| `O␣` | 24 × 45 + 36 | 1116 | `10001011100` |
| `WO` | 32 × 45 + 24 | 1464 | `10110111000` |
| `RL` | 27 × 45 + 21 | 1236 | `10011010100` |
| `D` | 13 | 13 | `001101` |

That's 4 + 9 + 5 × 11 + 6 = **74 bits** so far.

## Field 4: the end

The rest is filler, but it follows strict rules:

1. A **terminator** of up to four `0` bits marks the end of the message.
   74 + 4 = 78 bits.
2. More `0` bits round up to a whole byte: 2 more makes **80 bits**, exactly
   10 bytes.
3. The code has room for 16 data bytes, so the last 6 are **padding bytes**,
   which alternate `11101100` and `00010001`. In hex that's the `EC 11 EC 11
   EC 11` at the end.

Padding is why many QR codes have room to spare. A version 1-M code holds up
to 20 alphanumeric characters, and we used 11. (My
[encoder](../../projects/qr-codes/qr-workbench-encoder/) lets you put your own
bytes in that space, which is a topic for another day.)

## What the smudge does to the message

Now let's read the **smudged** code with no error correction. Three data
codewords come out wrong:

| Codeword | Should be | Reads as |
|---|---|---|
| D1 | `5B` = `01011011` | `40` = `01000000` |
| D3 | `78` = `01111000` | `7A` = `01111010` |
| D4 | `D1` = `11010001` | `A9` = `10101001` |

The mode is still `0010`, since it's in D0, which wasn't damaged. But the
character count straddles D0 and D1, and D1 is damaged:

```
000001000 = 8
```

The count now says **8** characters instead of 11, and the pairs that follow
are wrong too. Decoded as-is, the smudged code reads:

```
0BL DJWO
```

That's what happens without error correction: one small smudge, and the
message is nonsense, *with the wrong length*. Damage can hit any part of the
bitstream, including the fields that say how to read the rest.

## In the decoder

On the **3. Recover Data** tab, **Decode Mode** and **Decode Size** outline
the mode and character-count bits directly on the codewords, including the
count crossing from D0 into D1.

<!-- TODO: screenshot of Decode Mode / Decode Size with the outlined bits -->

## What's next

We need to fix D1, D3, and D4. The decoder doesn't know they're the broken
ones, though, and it doesn't know what they should be. The 10 error-correction
codewords will tell us both. To understand how, we need a little math that
works on bytes, which is [Part 6](../qr-06-finite-fields/).
