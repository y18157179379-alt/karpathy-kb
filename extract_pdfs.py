import pdfplumber
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

raw_dir = r"C:\殷浩哲\my-knowledge-base\raw"
output_dir = r"C:\殷浩哲\my-knowledge-base\txt"
os.makedirs(output_dir, exist_ok=True)

files = sorted([f for f in os.listdir(raw_dir) if f.endswith(".pdf")])

for f in files:
    pdf_path = os.path.join(raw_dir, f)
    txt_name = f.replace(".pdf", ".txt")
    txt_path = os.path.join(output_dir, txt_name)

    sep = "=" * 60
    print(f"\n{sep}")
    print(f"FILE: {f}")
    print(sep)

    all_text = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            print(f"Pages: {len(pdf.pages)}")
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    all_text.append(f"--- Page {i+1} ---\n{text}")

        full_text = "\n\n".join(all_text)
        print(f"Extracted {len(full_text)} characters")

        with open(txt_path, "w", encoding="utf-8") as out:
            out.write(full_text)
        print(f"Saved to: {txt_path}")

        preview = full_text[:800]
        print(f"\nPREVIEW (first 800 chars):")
        print(preview)

    except Exception as e:
        print(f"ERROR: {e}")

print("\n\nDone.")

print("\nOutput files:")
for f2 in os.listdir(output_dir):
    print(f"  {f2}")
