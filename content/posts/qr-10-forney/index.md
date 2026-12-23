---
title: "How QR Codes Work, Part 10: Forney and the Repair"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 10
tags: [qr-codes, error-correction, math]
summary: "We know where the three errors are. The Forney algorithm works out what each damaged byte should have been, and HELLO WORLD comes back."
---

After [Part 9](../qr-09-chien-search/), we know the smudge damaged **D1, D3,
and D4**. We still don't know what those bytes *should* be. That's the last
step, and it uses the **Forney algorithm**.

## What we're looking for

Remember from [Part 6](../qr-06-finite-fields/) that an error is the set of
bits that got flipped, and fixing it means XORing it back:

```
correct byte = what we read ⊕ error
```

So for each damaged codeword, we need its **error value**. Forney calculates
it from two polynomials we already have from
[Part 8](../qr-08-error-locator/):

- the **error locator**, Λ(*x*) = `C2·x³ + 29·x² + 10·x + 01`
- the **error evaluator**, Ω(*x*) = `2D·x² + 89·x + 61`

## The formula

For an error at location *X*, the error value is:

```
          Ω(X⁻¹)
e = X · ─────────
          Λ′(X⁻¹)
```

*X*⁻¹ is the root we found in Part 9. Λ′ is the **derivative** of the error
locator.

I won't derive the formula here; the short version is that Ω mixes all the
error values together, and dividing by Λ′ at one error's root separates out
that error's value. (The extra *X* in front is there because the QR code's
generator polynomial starts at α⁰. Other Reed–Solomon codes use a slightly
different version.)

## A derivative with a twist

Taking a derivative in GF(256) follows the usual rule (bring the power down
and multiply), with one surprise. Multiplying by 2 means adding a value to
itself, and in GF(256) that's always zero. Multiplying by 3 is adding it
three times, which is the same as adding it once. So:

- terms with an **even** power disappear
- terms with an **odd** power just lose one from the power

```
Λ(x)  = C2·x³ + 29·x² + 10·x + 01
Λ′(x) = C2·x²         + 10
```

## Working it out

Here's the whole calculation for D1:

1. Its error location is *X* = `8F`, and the root was *X*⁻¹ = `F5`.
2. Ω(`F5`) = `40`
3. Λ′(`F5`) = `4A`
4. *e* = `8F` × `40` ÷ `4A` = **`1B`**

That's the `1B` from Part 6, the difference between what D1 should be (`5B`)
and what the smudge turned it into (`40`). The decoder never saw the original
code. It worked out the exact flipped bits from the 26 bytes it read.

All three errors:

| Codeword | *X* | *X*⁻¹ | Ω(*X*⁻¹) | Λ′(*X*⁻¹) | Error value |
|---|---|---|---|---|---|
| D1 | `8F` | `F5` | `40` | `4A` | `1B` |
| D3 | `EA` | `F3` | `0F` | `D9` | `02` |
| D4 | `75` | `FB` | `BC` | `13` | `78` |

As a check, the three error values should add up to S0, which we predicted in
[Part 7](../qr-07-syndromes/): `1B ⊕ 02 ⊕ 78 = 61`. ✓

## The repair

XOR each error value into its codeword:

| Codeword | Read as | Error | Corrected |
|---|---|---|---|
| D1 | `40` | `1B` | `5B` |
| D3 | `7A` | `02` | `78` |
| D4 | `A9` | `78` | `D1` |

Those are exactly the original bytes from [Part 5](../qr-05-bitstream/).

One more check: the decoder recalculates the syndromes on the corrected
codewords. They're all `00` now, so the block is a valid codeword again. If
they weren't, the decoder would refuse to call it corrected.

The data codewords are back to:

```
20 5B 0B 78 D1 72 DC 4D 43 40 EC 11 EC 11 EC 11
```

Mode `0010`, count 11, and the pairs `HE`, `LL`, `O␣`, `WO`, `RL`, then `D`:

```
HELLO WORLD
```

## In the decoder

On the **4. Error Correction** tab:

- **Calculate Error Values** runs Forney and shows each error value next to
  its codeword.
- **Apply Corrections** XORs them in, checks that the syndromes are all zero,
  and marks the corrected codewords.
- **Decode Message** reads the repaired bitstream.

<!-- TODO: screenshot of the final decoded message with the corrected codewords marked -->

My decoder's Forney step is adapted from ZXing. It computes the same value in
a slightly different form, with a product over the other error locations in
place of Λ′, but the numbers come out the same.

## The whole journey

That's every step a scanner takes, from squares to text:

1. [Find the grid](../qr-01-anatomy/) using the finder and timing patterns.
2. [Read the format information](../qr-02-format-information/): level M,
   mask 2.
3. [Remove the mask](../qr-03-masking/).
4. [Follow the zigzag](../qr-04-zigzag-and-interleaving/) to get 26
   codewords.
5. [Decode the bitstream](../qr-05-bitstream/), which without repair gives
   `0BL DJWO`.
6. [Learn the byte arithmetic](../qr-06-finite-fields/).
7. [Calculate syndromes](../qr-07-syndromes/) and find that something is
   wrong.
8. [Build the error locator](../qr-08-error-locator/): 3 errors.
9. [Search for its roots](../qr-09-chien-search/): D1, D3, D4.
10. Calculate the error values, repair, and read `HELLO WORLD`.

A phone does all of that in a fraction of a second. Now you can do it by hand.

If you want to keep going, try breaking codes on purpose. My
[encoder](../../projects/qr-codes/qr-workbench-encoder/) can damage specific
codewords, and the [decoder](https://odyhibit.github.io/QR_workbench/decoder.html)
will show you every step of the repair. Try damaging 5 codewords, then 6,
and watch what happens at the limit.
