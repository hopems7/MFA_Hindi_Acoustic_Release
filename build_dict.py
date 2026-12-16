#!/usr/bin/env python3
#Builds a complete MFA-format pronunciation dictionary for Hindi using
#Epitran's rule-based Hindi G2P system. Each transcript is processed to
#extract words and generate pronunciations. The resulting dictionary
#can be used to train MFA and align datasets.

import argparse
import sys
from pathlib import Path

try:
    import epitran
    import panphon
except ImportError:
    print("epitran and panphon are required: pip install epitran panphon", file=sys.stderr)
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus_dir", type=Path, help="Directory containing .lab files")
    parser.add_argument("output_dict", help="Path to write the MFA-format dictionary")
    args = parser.parse_args()

    epi = epitran.Epitran("hin-Deva")
    ft = panphon.FeatureTable()

    vocab = set()
    lab_files = sorted(args.corpus_dir.rglob("*.lab"))
    if not lab_files:
        print(f"No .lab files found in {args.corpus_dir}", file=sys.stderr)
        sys.exit(1)

    for lab_path in lab_files:
        text = lab_path.read_text(encoding="utf-8").strip()
        for word in text.split():
            vocab.add(word)

    print(f"Found {len(vocab)} unique words across {len(lab_files)} files")

    skipped = []
    entries_written = 0
    with open(args.output_dict, "w", encoding="utf-8") as f:
        for word in sorted(vocab):
            try:
                ipa = epi.transliterate(word)
                #Uses panphon's proper IPA segmenter, so aspirated consonants (kʰ), long
                #vowels (aː), breathy-voiced stops (ɡ̤), and affricates (t͡ʃʰ) remain
                #as single phones instead of reducing to separate diacritic characters.
                segs = ft.ipa_segs(ipa)
                if not segs:
                    skipped.append((word, "no segments produced"))
                    continue
                f.write(f"{word}\t{' '.join(segs)}\n")
                entries_written += 1
            except Exception as e:
                skipped.append((word, str(e)))

    print(f"Wrote {entries_written} entries to {args.output_dict}")
    if skipped:
        print(f"Skipped {len(skipped)} words due to errors:", file=sys.stderr)
        for w, e in skipped[:10]:
            print(f"  {w}: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
