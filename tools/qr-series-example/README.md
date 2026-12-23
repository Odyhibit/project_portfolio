# QR series worked example

Generates the HELLO WORLD (1-M, mask 2) example and figures used in the
"How QR Codes Work" posts. Pure Python, no dependencies.

    python qrex.py 2 "[12,17,15,20]"   # mask 2, smudge rows 12-15, cols 17-20 -> ex.json + printed values
    python render.py                    # writes fig/*.svg and fig/*.png from ex.json

Then copy the files from fig/ into the matching content/posts/qr-* bundles.
