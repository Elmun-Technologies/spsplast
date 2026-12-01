# 2026-12-01 (egasi): +998 33 338 77 72 kerak emas — faqat 888 77 72. Kontaktlar beti (127) pages9 dan qayta olinadi (out13 -> out14).
import sys, pikepdf
VAR = sys.argv[1]
pdf = pikepdf.open(f'/tmp/pdfw/out13_{VAR}.pdf'); assert len(pdf.pages) == 128
p9 = pikepdf.open(f'/tmp/pdfw/p9/pages9_{VAR}.pdf'); assert len(p9.pages) == 22
pdf.pages[126] = p9.pages[4]
pdf.save(f'/tmp/pdfw/out14_{VAR}.pdf', linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', VAR, len(pdf.pages))
