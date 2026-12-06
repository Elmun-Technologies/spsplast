import pikepdf, sys
src, p9f, dst = sys.argv[1:4]
pdf = pikepdf.open(src); assert len(pdf.pages) == 128
p9 = pikepdf.open(p9f); assert len(p9.pages) == 23
for s, d in ((0, 0), (1, 1), (5, 127)): pdf.pages[d] = p9.pages[s]
pdf.save(dst, linearize=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('ok', len(pdf.pages))
